import _thread
import time
import sys

import PyQt5 as pyqt
from PyQt5 import QtCore
from PyQt5 import QtGui
from PyQt5 import QtWidgets
from PyQt5.QtCore import pyqtSlot, pyqtSignal, QThread

from pyqtgraph import PlotWidget, plot
import pyqtgraph as pg
import numpy as np
import zmq

import falcon_clients.plot_live.live_ripple_stats_config as config


finished = False


class MainWindow(QtWidgets.QMainWindow ):

    def __init__(self, *args, **kwargs):
        super(MainWindow, self).__init__(*args, **kwargs)
        pg.setConfigOption('background', 'w')
        pg.setConfigOption('foreground', 'k')
        self.graphWidget = pg.PlotWidget()
        self.setCentralWidget(self.graphWidget)

        # plot data: x, y values
        self.stats = []
        self.thresh = []
        self.ts = []

        self.stats_plot = self.graphWidget.plot([], [], pen = "r", name="Signal")
        self.thresh_plot = self.graphWidget.plot([], [],pen = "b", name="Threshold")
        styles = {"color": "#f00", "font-size": "18px"}
        self.graphWidget.setTitle("Falcon client for ripple visualization")

        self.graphWidget.setLabel("left", "signal [microVolts]", **styles)
        self.graphWidget.setLabel("bottom", "time from start (s)", **styles)
        #Add legend
        self.graphWidget.addLegend()

        self._buffer = 3000

        self.start_time=0

        self.communication = Communication()
        self.communication.signal.connect(self.update_plot_data)
        self.communication.start()



    @pyqtSlot(np.ndarray)
    def update_plot_data(self, data):
        # extract time
        ts = data["timestamp"] / 1e6
        if self.start_time == 0:
            self.start_time = ts[0]

        ts = ts - self.start_time

        stats = list(data["signal"][:, 0])
        thresh = list(data["signal"][:, 1])

        if len(self.stats) > self._buffer:
            dbuff = len(self.stats) + len(stats) - self._buffer
            self.stats = self.stats[dbuff:]

        self.stats += stats

        if len(self.thresh) > self._buffer:
            self.thresh = self.thresh[dbuff:]

        self.thresh += thresh

        if len(self.ts) > self._buffer:
            self.ts = self.ts[dbuff:]

        self.ts += list(ts)
        self.thresh_plot.setData(self.ts, self.thresh)
        self.stats_plot.setData(self.ts, self.stats)


class Communication(QThread):

    signal = pyqtSignal(np.ndarray)

    def __init__(self):
        QThread.__init__(self)
        context = zmq.Context()
        self.socket = context.socket(zmq.SUB)
        self.socket.setsockopt(zmq.SUBSCRIBE, b"")
        self.socket.connect("tcp://localhost:7777")

    def run(self):
        start_time = 0
        dt = np.dtype([("timestamp", (np.uint64, 1)), ("signal", (np.double, 2))])

        while(1):
            data = self.socket.recv()
            data = np.frombuffer(data, dtype=dt)

            self.signal.emit(data)



# def plot_ripple_stats_live():
#
#     global finished
#
#     context = zmq.Context()
#     socket = context.socket(zmq.SUB)
#     socket.setsockopt(zmq.SUBSCRIBE, b"")
#     socket.connect("tcp://localhost:7777")
#
#     # create axes for plotting
#     hAx = plt.axes()
#
#     # create lists of line (one for each buffer)
#     hThreshold = []
#     hSignal = []
#
#     for b in range(config.nbuffers):
#
#         line = matplotlib.lines.Line2D([0], [0], color="green")
#         hSignal.append(line)
#         hAx.add_line(line)
#
#         line = matplotlib.lines.Line2D([0], [0], color="r")
#         hThreshold.append(line)
#         hAx.add_line(line)
#
#     # set fixed y-axis limits
#     plt.ylim([0, config.ylim])
#
#     plt.ion()
#     plt.show()
#
#     buffer_index = 0
#
#     start_time = 0
#
#     while not finished:
#
#         # get data
#         data = socket.recv()
#         data = np.frombuffer(data, dtype=dt)
#
#         # extract time
#         time = data["timestamp"] / 1e6 - start_time
#
#         if start_time == 0:
#             start_time = time[0]
#
#         # update plot
#         hSignal[buffer_index].set_xdata(time)
#         hSignal[buffer_index].set_ydata(data["signal"][:, 0])
#
#         hThreshold[buffer_index].set_xdata(time)
#         hThreshold[buffer_index].set_ydata(data["signal"][:, 1])
#
#         plt.xlim(time[-1] - config.nbuffers * (time[-1] - time[0]), time[-1])
#
#         plt.title("last timestamp = " + str(time[-1] + start_time) + " s")
#         #        plt.legend( handles=hAx )
#
#         plt.ylabel("signal [microVolts]")
#         plt.xlabel("time from start [s]")
#
#         plt.draw()
#         plt.pause(0.001)
#
#         buffer_index = buffer_index + 1
#         if buffer_index == config.nbuffers:
#             buffer_index = 0


def main():
    app = QtWidgets.QApplication(sys.argv)
    w = MainWindow()
    w.show()
    sys.exit(app.exec_())


# call main
if __name__ == "__main__":
    main()
