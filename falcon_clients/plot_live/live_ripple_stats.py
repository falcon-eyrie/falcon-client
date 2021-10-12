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
class RippleOutput:

    thresh: list = field(default_factory=list)
    stats: list = field(default_factory=list)
    ts: list = field(default_factory=list)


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

        self.communication = Communication()
        self.communication.signal.connect(self.hippo_ripple_plot.update_plot_data)
        self.communication.start()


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

        self._buffer = 3000

        self.start_time=0

    @pyqtSlot(RippleOutput)
    def update_plot_data(self, data):

        ts = data.ts
        stats= data.stats
        thresh= data.thresh

        if len(self.stats) > self._buffer*5:
            dbuff = len(self.stats) + len(stats) - self._buffer
            self.stats = self.stats[dbuff:]
            self.thresh = self.thresh[dbuff:]
            self.ts = self.ts[dbuff:]


        self.stats += stats
        self.thresh += thresh
        self.ts += ts
        self.thresh_plot.setData(self.ts, self.thresh)
        self.stats_plot.setData(self.ts, self.stats)





class Communication(QThread):

    signal = pyqtSignal(RippleOutput)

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
            data = self.interprete_data(data)

            self.signal.emit(data)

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

        return RippleOutput(thresh, stats, list(ts))

    def interprete_flatbufferdata(self, data):
        from falcon_clients.plot_live.RootMsg import RootMsg
        from flatbuffers import flexbuffers


        packet = RootMsg.GetRootAs(data)
        d = flexbuffers.GetRoot(packet.DataAsNumpy())
        print(len(d))
        processor = packet.Source().Processor()
       # print(data)
        print(processor)


def main():
    app = QtWidgets.QApplication(sys.argv)
    w = MainWindow()
    w.show()
    sys.exit(app.exec_())


# call main
if __name__ == "__main__":
    main()
