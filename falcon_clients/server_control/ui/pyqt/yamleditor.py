
from PyQt4 import QtGui
from PyQt4.QtCore import Qt

class YamlEditor(QtGui.QPlainTextEdit):
    
    def __init__(self, parent=None):
        
        QtGui.QPlainTextEdit.__init__(self, parent)
        
        #option = self.document().defaultTextOption()
        #option.setFlags( option.flags() | QtGui.QTextOption.ShowTabsAndSpaces )
        #self.document().setDefaultTextOption(option)
    
    def keyPressEvent(self, event):
        txt = event.text()
        
        if event.key()==Qt.Key_Tab:
            txt = "    "
        
        fake_event = QtGui.QKeyEvent( event.type(), event.key(), event.modifiers(), txt, event.isAutoRepeat(), event.count() )
        
        QtGui.QPlainTextEdit.keyPressEvent(self,fake_event)
