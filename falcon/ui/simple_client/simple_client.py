from PyQt4 import QtGui
from PyQt4.QtGui import QApplication, QMainWindow
from PyQt4.QtCore import QThread, pyqtSignal, pyqtSlot

import sys

from falcon_client_design import Ui_MainWindow

from falcon.falcon_server import Falcon, FalconEvents

class FalconEventThread(QThread):
    
    event = pyqtSignal(dict)
    
    def __init__(self):
        QThread.__init__(self)
        self._falcon = FalconEvents()
        self._done = False
    
    def __del__(self):
        self.stop()
    
    def stop(self):
        self._done = True
        self.wait()
    
    def run(self):
        while not self._done:
            while self._falcon.poll():
                event = self._falcon.parse_event( self._falcon.get_next_event() )
                self.event.emit( event )
            self.msleep(100)
        self._done = True

class FalconClientWindow(QMainWindow):
    def __init__(self):
        QMainWindow.__init__(self)
        
        self.ui = Ui_MainWindow()
        self.ui.setupUi(self)
        
        self.thread = FalconEventThread()
        self.falcon = Falcon()
        
        self.thread.event.connect( self.show_event )
        
        self.thread.start()
    
    @pyqtSlot(dict)
    def show_event(self, event):
        
        color = 'Black'
        
        if event['kind']=='debug':
            target = self.ui.textEdit
            fmt = '<font color="{color}"><b>{when:%H:%M:%S}</b> {what}</font> <font color="ForestGreen"><i>{where}</i></font><br>';
        else:
            target = self.ui.textEdit_2
            fmt = '<font color="{color}"><b>{when:%H:%M:%S}</b> {kind} - {what}</font><br>';
            if event['kind']=='info':
                color = 'RoyalBlue'
            elif event['kind']=='update':
                color = 'OrangeRed'
        
        cursor = target.textCursor()
        cursor.setPosition(0)
        cursor.insertHtml( fmt.format(color=color,**event) )
        
    def start_processing(self):
        self.ui.groupBox_3.setEnabled(False)
        try:
            self.falcon.graph_start()
        except:
            QtGui.QMessageBox.warning(self, 'Error', 'Error starting graph processing')
        self.ui.groupBox_3.setEnabled(True)
    
    def stop_processing(self):
        self.ui.groupBox_3.setEnabled(False)
        try:
            self.falcon.graph_stop()
        except:
            QtGui.QMessageBox.warning(self, 'Error', 'Error stopping graph processing')
        self.ui.groupBox_3.setEnabled(True)
        
    def quit_falcon_server(self):
        self.ui.groupBox_3.setEnabled(False)
        try:
            self.falcon.server_quit()
        except:
            QtGui.QMessageBox.warning(self, 'Error', 'Error quitting falcon server')
        self.ui.groupBox_3.setEnabled(True)

def main(app):
    window = FalconClientWindow()
    window.show()
    return app.exec_()
    

app = QApplication(sys.argv)
sys.exit(main(app))
