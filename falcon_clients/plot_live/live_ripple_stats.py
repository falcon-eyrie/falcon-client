import _thread
import time
import sys

import PyQt5 as pyqt
from PyQt5 import QtCore
from PyQt5 import QtGui
from PyQt5 import QtWidgets
from PyQt5.QtCore import pyqtSlot, pyqtSignal, QThread, Qt

from pyqtgraph import PlotWidget, plot
import pyqtgraph as pg
import numpy as np
import zmq
from dataclasses import *
import flatbuffers
import falcon_clients.plot_live.DataSource
import falcon_clients.plot_live.live_ripple_stats_config as config

@dataclass
class EventOutput:

    ts: list = field(default_factory=list)
    name: str = ""
    destination: str = "HIPPOCAMPUS_detector"

@dataclass
class RippleOutput:

    thresh: list = field(default_factory=list)
    stats: list = field(default_factory=list)
    ts: list = field(default_factory=list)
    destination: str = "HIPPOCAMPUS_detector"


class MainWindow(QtWidgets.QMainWindow):

    def __init__(self):
        super(MainWindow, self).__init__()

        self.hippo_ripple_plot = RipplePlot("Hippocampus statistical output")
        self.cortex_ripple_plot = RipplePlot("Cortex statistical output")

        w = QtWidgets.QWidget()
        l = QtWidgets.QVBoxLayout(w)
        l.addWidget(self.hippo_ripple_plot)
        l.addWidget(self.cortex_ripple_plot)
        self.setCentralWidget(w)
        self.hippo_ripple_plot.xaxis.setXLink(self.cortex_ripple_plot.xaxis)


        self.communication = Communication()
        self.communication.signal.connect(self.update_signals)
        self.communication.event.connect(self.update_events)
        self.communication.start()

    @pyqtSlot(RippleOutput)
    def update_signals(self, ripple_signal):
        if ripple_signal.destination == b"HIPPOCAMPUS_detector":
            self.hippo_ripple_plot.update_plot_data(ripple_signal)
        elif ripple_signal.destination == b"CORTEX_detector":
            self.cortex_ripple_plot.update_plot_data(ripple_signal)

    @pyqtSlot(EventOutput)
    def update_events(self, events):
        if events.destination in [b"HIPPOCAMPUS_detector", b"stimulation_trigger"] :
            self.hippo_ripple_plot.update_event(events)
        elif events.destination == b"CORTEX_detector":
            self.cortex_ripple_plot.update_event(events)



class RipplePlot(QtWidgets.QWidget):

    def __init__(self, title):
        super(QtWidgets.QWidget, self).__init__()
        pg.setConfigOption('background', 'w')
        pg.setConfigOption('foreground', 'k')


        self.graphWidget = pg.PlotWidget()
        self.graphWidget.setMouseEnabled(x=True, y=False)
        l = QtWidgets.QVBoxLayout()
        l.addWidget(self.graphWidget)
        self.setLayout(l)


        # plot data: x, y values
        self.stats = []
        self.thresh = []
        self.ts = []

        self.stats_plot = self.graphWidget.plot([], [], pen = "r", name="Signal")
        self.thresh_plot = self.graphWidget.plot([], [],pen = "b", name="Threshold")
        styles = {"color": "#f00", "font-size": "18px"}
        self.graphWidget.setTitle(title)

        self.graphWidget.setLabel("left", "signal [microVolts]", **styles)
        self.graphWidget.setLabel("bottom", "time from start [s]", **styles)
        #Add legend
        self.graphWidget.addLegend()

        self._buffer = 2 #s

        self.start_time=0
        self.end_time = 0
        self.display_events = []

    @property
    def xaxis(self):
        return self.graphWidget

    def update_plot_data(self, data):
        from itertools import compress
        ts = data.ts
        stats= data.stats
        thresh= data.thresh

        self.stats += stats
        self.thresh += thresh
        self.ts += ts

        if ts[-1] - self.ts[0] > self._buffer:
            dbuff = np.where(self.ts > ts[-1]-self._buffer)[0]
            self.stats = self.stats[dbuff[0]:]
            self.thresh = self.thresh[dbuff[0]:]
            self.ts = self.ts[dbuff[0]:]
        self.end_time = self.ts[-1]
        self.thresh_plot.setData(self.ts, self.thresh)
        self.stats_plot.setData(self.ts, self.stats)

    def update_event(self, event):

        ts = event.ts
        name = event.name
        style = {"color":"r"} if name=="d" else {"color":"b"}
        label_style =  {"position":0.4, "color":"k"} if name=="ripple" else {"position": 0.5, "color":"k"}
        item = pg.InfiniteLine(pos=ts, name=name, label=name, labelOpts=label_style, pen=style)

        self.display_events.append((ts, item))
        self.graphWidget.addItem(item)

        for ts, event in self.display_events:
            if ts < self.end_time - self._buffer:
                self.graphWidget.removeItem(event)
                del event
            else:
                break







class Communication(QThread):

    signal = pyqtSignal(RippleOutput)
    event = pyqtSignal(EventOutput)

    def __init__(self):
        QThread.__init__(self)
        context = zmq.Context()
        self.socket = context.socket(zmq.SUB)
        self.socket.setsockopt(zmq.SUBSCRIBE, b"")
        self.socket.connect("tcp://localhost:7777")

        self.start_time = 0

    def run(self):

        while(1):
            data = self.socket.recv()
            self.interprete_flatbufferdata(data)

    def interprete_data(self, data):
        # extract time
        dt = np.dtype([("timestamp", (np.uint64, 1)), ("signal", (np.double, 2))])

        data = np.frombuffer(data, dtype=dt)
        ts = data["timestamp"] / 1e6
        if self.start_time == 0:
            self.start_time = ts[0]

        ts = ts - self.start_time

        stats = list(data["signal"][:, 0])
        thresh = list(data["signal"][:, 1])
        self.signal.emit(RippleOutput(thresh, stats, list(ts)))


    def interprete_flatbufferdata(self, data):
        from falcon_clients.plot_live.RootMsg import RootMsg
        from flatbuffers import flexbuffers

        packet = RootMsg.GetRootAs(data)
        processor = packet.Source().Processor()

        data =flexbuffers.Loads(packet.DataAsNumpy().tobytes())

        if(data["type"] == "multichannel"):
            ts = np.array(data["timestamps"] )/ 1e6
            if self.start_time == 0:
                self.start_time = ts[0]

            ts = ts - self.start_time

            stats = list(data["data"][0::data["nchannels"]])
            thresh = list(data["data"][1::data["nchannels"]])


            self.signal.emit(RippleOutput(thresh, stats, list(ts), processor))

        elif data["type"] == "event":
            ts = data["hardware_ts"] / 1e6
            if self.start_time == 0:
                self.start_time = ts

            ts = ts - self.start_time
            name = data["event"]

            self.event.emit(EventOutput(ts, name, processor))




def main():
    app = QtWidgets.QApplication(sys.argv)
    w = MainWindow()
    w.show()
    sys.exit(app.exec_())


# call main
if __name__ == "__main__":
    main()
