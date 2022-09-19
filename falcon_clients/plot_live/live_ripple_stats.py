import _thread
import time
import sys

import PyQt5 as pyqt
from PyQt5 import QtCore
from PyQt5 import QtGui
from PyQt5 import QtWidgets
from PyQt5.QtCore import pyqtSlot, pyqtSignal, QThread, Qt
from PyQt5.QtGui import QKeySequence
from PyQt5.QtWidgets import QAction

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

@dataclass
class RawOutput:

    data: list = field(default_factory=list)
    ts: list = field(default_factory=list)
    destination: str = "HIPPOCAMPUS_detector"

class MainWindow(QtWidgets.QMainWindow):

    def __init__(self):
        super(MainWindow, self).__init__()

        self.hippo_ripple_plot = RipplePlot("Hippocampus statistical output")
        self.cortex_ripple_plot = RipplePlot("Cortex statistical output")

        self.hippo_raw_plot = RawPlot("Hippocampus raw signal")
        self.cortex_raw_plot = RawPlot("Cortex raw signal")

        w = QtWidgets.QWidget()
        l = QtWidgets.QVBoxLayout(w)
        l.addWidget(self.hippo_ripple_plot)
        l.addWidget(self.cortex_ripple_plot)
        l.addWidget(self.cortex_raw_plot)
        l.addWidget(self.hippo_raw_plot)

        self.setCentralWidget(w)
        # self.hippo_raw_plot.xaxis.setXLink(self.cortex_ripple_plot.xaxis)
        # self.hippo_raw_plot.xaxis.setXLink(self.hippo_ripple_plot.xaxis)
        # self.hippo_raw_plot.xaxis.setXLink(self.cortex_raw_plot.xaxis)

        self.communication = Communication()
        self.communication.signal.connect(self.update_signals)

        self.communication.event.connect(self.update_events)
        self.communication.start()

        self.exit=QAction("Exit Application",shortcut=QKeySequence("Ctrl+q"),triggered=lambda:self.closeEvent)
        self.addAction(self.exit)
    def closeEvent(self, event):
        self.communication.terminate()
        del self.communication
        super(MainWindow, self).closeEvent(event)


    @pyqtSlot(RawOutput)
    def update_signals(self, signal):
        if signal.destination == b"rebuffer1":
            self.hippo_raw_plot.update_plot_data(signal)
        if signal.destination == b"rebuffer2":
            self.cortex_raw_plot.update_plot_data(signal)
        if signal.destination == b"HIPPOCAMPUS_detector":
             self.hippo_ripple_plot.update_plot_data(signal)

        if signal.destination == b"CORTEX_detector":
             self.cortex_ripple_plot.update_plot_data(signal)

    @pyqtSlot(EventOutput)
    def update_events(self, events):
        if events.destination in [ b"stimulation_trigger"]:
            self.hippo_raw_plot.update_event(events)
            self.cortex_raw_plot.update_event(events)

class RawPlot(QtWidgets.QWidget):

    def __init__(self, title):
        super(QtWidgets.QWidget, self).__init__()
        pg.setConfigOption('background', 'w')
        pg.setConfigOption('foreground', 'k')


        self.graphWidget = pg.PlotWidget()
        self.graphWidget.setMouseEnabled(x=True, y=False)
        l = QtWidgets.QVBoxLayout()
        l.addWidget(self.graphWidget)
        self.setLayout(l)


        styles = {"color": "#f00", "font-size": "18px"}
        self.graphWidget.setTitle(title)

        self.graphWidget.setLabel("left", "signal [microVolts]", **styles)
        self.graphWidget.setLabel("bottom", "time from start [s]", **styles)
        #Add legend
        self.graphWidget.addLegend()

        self._buffer = 1 #s
        # plot data: x, y values
        self.data = []
        self.data_plot = []
        self.ts = []
        self.color = ["r", "g", "b"]
        self.start_time=0
        self.end_time = 0
        self.display_events = []
        self.shift = 300

    @property
    def xaxis(self):
        return self.graphWidget
    def update_plot_data(self, data):
        channel_number = data.data.shape[1]

        if len(self.data_plot) < channel_number: # plot empty - first packet received

            for i in range(channel_number-len(self.data_plot)):
                plot_obj = self.graphWidget.plot([], [], pen=self.color[i])
                self.data_plot.append(plot_obj)
                self.data.append([])

        self.ts += data.ts

        for i in range(channel_number):
            self.data[i] += list(data.data[:,i]+i*self.shift)

        if self.ts[-1] - self.ts[0] > self._buffer:
            dbuff = np.where(self.ts > self.ts[-1]-self._buffer)[0]
            self.ts = self.ts[dbuff[0]:]
            self.update_event()
            for i in range(channel_number):
                self.data[i] = self.data[i][dbuff[0]:]

        self.end_time = self.ts[-1]
        for i in range(channel_number):
            self.data_plot[i].setData(self.ts, self.data[i])

    def update_event(self, event=None):

        if event is not None:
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
class RipplePlot(RawPlot):

    def __init__(self, title):
        super().__init__(title)
        self.shift = 0
        self.data = [[],[]]
        self.data_plot.append(self.graphWidget.plot([], [], pen = "r", name="Signal"))
        self.data_plot.append(self.graphWidget.plot([], [],pen = "b", name="Threshold"))



class Communication(QThread):

    ripple = pyqtSignal(RippleOutput)
    signal = pyqtSignal(RawOutput)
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


    def interprete_flatbufferdata(self, data):
        from falcon_clients.plot_live.RootMsg import RootMsg
        from flatbuffers import flexbuffers

        packet = RootMsg.GetRootAs(data)
        processor = packet.Source().Processor()

        data = flexbuffers.Loads(packet.DataAsNumpy().tobytes())
        if(data["type"] == "multichannel"):
            ts = np.array(data["timestamps"] )/1e6 #30000
            if self.start_time == 0:
                self.start_time = ts[0]

            ts = ts - self.start_time
            #
            data = np.array(data["data"]).reshape((data["nsamples"],data["nchannels"]))
            self.signal.emit(RawOutput(data, list(ts), processor))

        elif data["type"] == "event":
            ts = data["hardware_ts"]/1e6 #30000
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
