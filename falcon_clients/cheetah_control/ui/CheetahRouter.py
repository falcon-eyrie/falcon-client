from PyQt4 import QtGui
from PyQt4.QtGui import QApplication, QMainWindow, QWidget, QDialog, QErrorMessage, QMessageBox, QLabel
from PyQt4.QtCore import pyqtSlot, pyqtSignal, QSettings, QFileInfo, QThread
#from PyQt4.QtCore import QThread, pyqtSignal, pyqtSlot, Qt, QCoreApplication

from CheetahControl import Ui_MainWindow
from widget import Ui_Container as widget_ui
from event_group import Ui_Container as event_group_ui
from event_edit_dialog import Ui_Dialog
from command_edit_dialog import Ui_Command_Dialog

import sys
import argparse
import re
import os

import fklab.utilities.yaml as yaml
import zmq

import cheetah

#class Event(object):
    #def __init__(self, eventstring, ttl=0, eventid=0, timestamp=None):
        
        #self.string = eventstring
        #self.ttl = ttl
        #self.eventid = eventid
        #self.timestamp = timestamp
    
    #def dump(self):
        #fmt = ''
        #if self.timestamp is not None:
            #fmt = ' {timestamp}' + fmt
        
        #if self.eventid!=0 or len(fmt)>0:
            #fmt = ' {eventid}' + fmt
        
        #if self.ttl!=0 or len(fmt)>0:
            #fmt = ' {ttl}' + fmt
        
        #if re.match('^[a-zA-Z0-9]+$', self.string):
            #fmt = '{event}' + fmt
        #else:
            #fmt = '"{event}"' + fmt
        
        #return fmt.format( event=self.string, ttl=self.ttl, eventid=self.eventid, timestamp=self.timestamp )
    
    #@staticmethod
    #def parse( s ):
        ## "event string" [TTL [ID [timestamp]]]
        ## event [TTL [ID [timestamp]]]
        
        #m = re.match( '"([^"]+)"', s )
        
        #if (m):
            #data = [ m.groups()[0] ]
            #data.extend( s[m.end():].split() )
        #else:
            #data = s.split()
        
        #if len(data)==0 or len(data)>4:
            #raise ValueError()
        
        #return Event( *data )
    
    #@property
    #def string(self):
        #return self._string
    
    #@string.setter
    #def string(self, value):
        #self._string = str(value)
    
    #@property
    #def ttl(self):
        #return self._ttl
    
    #@ttl.setter
    #def ttl(self, value):
        #self._ttl = int(value)
    
    #@property
    #def eventid(self):
        #return self._eventid
    
    #@eventid.setter
    #def eventid(self, value):
        #self._eventid = int(value)
    
    #@property
    #def timestamp(self):
        #return self._timestamp
    
    #@timestamp.setter
    #def timestamp(self, value):
        #self._timestamp = value if value is None else long(value)
    
#class EventEditDialog(QDialog):
    #def __init__(self, title='', events=[], **kwargs):
        #QDialog.__init__(self, **kwargs)
        
        ##1. set up the user interface from Designer
        #self.ui = Ui_Dialog()
        #self.ui.setupUi(self)
        
        #self._title = str(title)
        #self.ui.events_title.setText(self._title)
        
        #self._events = events
        
        ##build text
        #txt = [ e.dump() for e in events ]
        #txt = '\n'.join(txt)
        
        #self.ui.plainTextEdit.setPlainText( txt )
        
    #@pyqtSlot()
    #def validate(self):
        
        #txt = str(self.ui.plainTextEdit.toPlainText())
        #txt = txt.splitlines()
        #txt = [ x.strip() for x in txt ]
        #txt = filter( None, txt )
        
        #events = []
        #invalid = []
        
        #for k in txt:
            
            #try:
                #event = Event.parse( k )
            #except:
                #event = None
        
            #events.append(event)
        
        #errors = [ k+1 for k,e in enumerate(events) if e is None ]
        
        #if len(errors)>0:
            #self.ui.errorlabel.setText("Error parsing events on lines " + str(errors))
        #else:
            #self.ui.errorlabel.setText("")
            #self._events = events
            #self._title = str(self.ui.events_title.text())
            #self.accept()

_delimiter = ' : '

class CommandEditDialog(QDialog):
    def __init__(self, groupname='', commands=[], **kwargs):
        QDialog.__init__(self, **kwargs)
        
        # set up the user interface from Designer
        self.ui = Ui_Command_Dialog()
        self.ui.setupUi(self)
        
        self.set_group_name(groupname)
        self.set_commands(commands)
        
        self.ui.combo_command.addItems( [ k for k,v in cheetah.commands.iteritems()] )
        self.ui.combo_command.setCurrentIndex( 0 )
        
    @pyqtSlot(int)
    def select_command(self, index):
        self.ui.label_help.clear()
        cmdtext = cheetah.commands.values()[index][0]
        helptext = cheetah.commands.values()[index][1]
        self.ui.label_help.append(cmdtext)
        if isinstance(helptext, list):
            for x in helptext:
                self.ui.label_help.append( x )
        else:
            self.ui.label_help.append(helptext)
        self.ui.edit_parameters.clear()
    
    @pyqtSlot()
    def add_command(self):
        cmd = str(self.ui.combo_command.currentText() )
        parm = str(self.ui.edit_parameters.text())
        
        if len(parm)==0:
            txt = cmd
        else:
            txt = _delimiter.join( [cmd, parm] )
        self.ui.edit_commands.append( txt )
    
    def update_command_list(self):
        self.ui.edit_commands.clear()
        
        for x in self._commands:
            self.ui.edit_commands.append(x)
    
    def group_name(self):
        return self._groupname
    
    def set_group_name(self, value):
        self._groupname = str(value)
        self.ui.edit_group_name.setText(self._groupname)
    
    def commands(self):
        cmds = str(self.ui.edit_commands.toPlainText())
        cmds = [ tuple(x.split(_delimiter, 1)) for x in cmds.splitlines() ]
        
        return cmds
    
    def set_commands(self, value):
        if not isinstance(value, list):
            raise ValueError('Expecting a list')
        
        cmds = [ _delimiter.join( x ) for x in value ]
        
        self.ui.edit_commands.clear()
        for x in cmds:
            self.ui.edit_commands.append( x )

class CommandGroupWidget(QWidget):
    
    submit_command = pyqtSignal(list)
    changed_command = pyqtSignal()
    remove_request = pyqtSignal()
    
    def __init__(self, parent=None, name='Command Group', commands=None, track=False):
        QWidget.__init__(self,parent)
        
        self.ui = event_group_ui()
        self.ui.setupUi(self)
        
        self._name = str(name)
        
        self._commands = commands or []
        self._buttons = []
        
        self._track= bool(track)
        
        self.update_buttons()
    
    @pyqtSlot()
    def remove_group(self):
        self.remove_request.emit()
    
    def update_buttons(self):
        
        self.ui.groupBox.setTitle(self._name)
        
        # first delete existing buttons
        for k in self._buttons:
            self.ui.verticalLayout_3.removeWidget(k)
            k.deleteLater()
        
        self._buttons = []
        
        def create_callback(e):
            return lambda: self.submit(e)
        
        # then add new buttons
        for idx,k in enumerate(self._commands):
            
            label, req = cheetah.commands[k[0]][2]( *k )
            
            btn = QtGui.QPushButton()
            btn.setText( label )
            btn.setCheckable(self._track)
            self.ui.verticalLayout_3.insertWidget( idx, btn )
            self._buttons.append(btn)
            btn.clicked.connect( create_callback(req) )
    
    def submit(self, req):
        if self._track:
            self.sender().setChecked(True)
        self.submit_command.emit(req)
        
    def selected(self):
        return bool(self.ui.groupBox.isChecked())
    
    def todict(self):
        d = dict( name=self._name, commands=[], track=self._track )
        for k in self._commands:
            d['commands'].append( list(k) )
        return d
    
    @pyqtSlot(bool)
    def toggle_tracking(self,val):
        self._track = bool(val)
        if not self._track:
            self.reset_tracking()
        for x in self._buttons:
            x.setCheckable(self._track)
        
    
    @pyqtSlot()
    def reset_tracking(self):
        for x in self._buttons:
            x.setChecked(False)
        
    
    @pyqtSlot()
    def edit_events(self):
        dlg = CommandEditDialog(parent=self, groupname = self._name, commands=self._commands)
        ok = dlg.exec_()
        
        if bool(ok):
            self._commands = dlg.commands()
            self._name = dlg.group_name()
            self.update_buttons()
            self.changed_command.emit()


#class EventGroupWidget(QWidget):
    
    #submit_event = pyqtSignal(Event)
    #changed_event = pyqtSignal()
    
    #def __init__(self, parent=None, name='Event Group', events=None):
        #QWidget.__init__(self,parent)
        
        #self.ui = event_group_ui()
        #self.ui.setupUi(self)
        
        #self._name = str(name)
        
        #self._events = events or []
        #self._buttons = []
        
        #self.update_event_buttons()
    
    #def update_event_buttons(self):
        
        #self.ui.groupBox.setTitle(self._name)
        
        ## first delete existing buttons
        #for k in self._buttons:
            #self.ui.verticalLayout_3.removeWidget(k)
            #k.deleteLater()
        
        #self._buttons = []
        
        #def create_callback(e):
            #return lambda: self.submit(e)
        
        ## then add new buttons
        #for k in self._events:
            #btn = QtGui.QPushButton()
            #btn.setText( k.string )
            #self.ui.verticalLayout_3.addWidget( btn )
            #self._buttons.append(btn)
            #btn.clicked.connect( create_callback(k) )
    
    #def submit(self, event):
        #self.submit_event.emit(event)
        
    #def selected(self):
        #return bool(self.ui.groupBox.isChecked())
    
    #def todict(self):
        #d = dict( name=self._name, events=[] )
        #for k in self._events:
            #d['events'].append( k.dump() )
        #return d
    
    #@pyqtSlot()
    #def edit_events(self):
        #dlg = EventEditDialog(parent=self, title = self._name, events=self._events)
        #ok = dlg.exec_()
        
        #if bool(ok):
            #self._events = dlg._events
            #self._name = dlg._title
            #self.update_event_buttons()
            #self.changed_event.emit()

#class EventSequenceWidget(QWidget):
    
    #submit_event = pyqtSignal(Event)
    #changed_event = pyqtSignal()
    
    #def __init__(self, parent=None, name = 'Event Sequence', events = None, autowrap=False):
        #QWidget.__init__(self, parent)
        
        #self.ui = widget_ui()
        #self.ui.setupUi(self)
        
        #self._name = str(name)
        
        #self._events = events or []
        #self._current_event = 0
        
        #self.ui.autowrap.setChecked( autowrap )
        
        #self.update_events()
    
    #def update_events(self):
        
        #self.ui.groupBox.setTitle(self._name)
        
        #if len(self._events)==0:
            #self.ui.event_previous.setText( "---" )
            #self.ui.event_current.setText( "---" )
            #self.ui.event_next.setText( "---" )
            #return
        
        #idx_previous = self._current_event - 1
        #idx_next = self._current_event + 1
        
        #wrap = self.ui.autowrap.isChecked()
        
        #if wrap:
            #idx_previous = idx_previous % len(self._events)
            #idx_next = idx_next % len(self._events)
        
        #if idx_previous<0:
            #self.ui.event_previous.setText( "---" )
        #else:
            #self.ui.event_previous.setText( self._events[idx_previous].string )
        
        #if self._current_event<len(self._events):    
            #self.ui.event_current.setText( self._events[self._current_event].string )
        #else:
            #self.ui.event_current.setText( "---" )
        
        #if idx_next>=len(self._events):
            #self.ui.event_next.setText( "---" )
        #else:
            #self.ui.event_next.setText( self._events[idx_next].string )
    
    #def selected(self):
        #return bool(self.ui.groupBox.isChecked())
    
    #def todict(self):
        #d = dict( name=self._name, autowrap=bool(self.ui.autowrap.isChecked()), events=[] )
        #for k in self._events:
            #d['events'].append( k.dump() )
        #return d
    
    #@pyqtSlot()
    #def autowrap_changed(self, value):
        #if len(self._events)>0:
            #self._current_event = self._current_event % len(self._events)
        #self.update_events()
        #self.changed_event.emit()
    
    #@pyqtSlot()
    #def event_back(self):
        #if self._current_event>0 or self.ui.autowrap.isChecked():
            #self._current_event = (self._current_event - 1) % len(self._events)
            #self.update_events()
    
    #@pyqtSlot()
    #def edit_events(self):
        #dlg = EventEditDialog(parent=self, title=self._name, events=self._events)
        #ok = dlg.exec_()
        
        #if bool(ok):
            #self._events = dlg._events
            #self._name = dlg._title
            #if self.ui.autowrap.isChecked():
                #self._current_event = min( self._current_event, max( len(self._events)-1, 0 ) )
            #else:
                #self._current_event = min( self._current_event, len(self._events) )
            #self.update_events()
            #self.changed_event.emit()
    
    #@pyqtSlot()
    #def restart_sequence(self):
        #self._current_event = 0
        #self.update_events()
    
    #@pyqtSlot()
    #def event_skip(self):
        
        #if self.ui.autowrap.isChecked():
            #self._current_event = (self._current_event + 1) % len(self._events)
        #else:
            #self._current_event = min( self._current_event + 1, len(self._events) )
        
        #self.update_events()
    
    #@pyqtSlot()
    #def event_submit(self):
        #if self._current_event<len(self._events) and len(self._events)>0:
            #self.submit_event.emit(self._events[self._current_event])
            #self.event_skip()
        

#sequences: [ { name: name, autowrap: bool, events: [string,string,[string,ttl,id,timestamp], '"string" ttl id timestamp'] }, ]
#groups: [ {name: name, events: [] }, ]

#def validate_event_sequence( d ):
    
    #if not isinstance( d, dict ):
        #return None
    
    #ret = dict()
    #ret['name'] = d.get('name','Event Sequence')
    #ret['autowrap'] = d.get('autowrap', False )
    #ret['events'] = list( d.get('events', [] ) )
    
    #ret['events'] = [ Event.parse(x) for x in ret['events'] ]
    
    #return ret

#def validate_event_group( d ):
    
    #if not isinstance( d, dict ):
        #return None
    
    #ret = dict()
    #ret['name'] = d.get('name','Event Group')
    #ret['events'] = list( d.get('events', [] ) )
    
    #ret['events'] = [ Event.parse(x) for x in ret['events'] ]
    
    #return ret



class CheetahThread(QThread):
    
    heartbeat = pyqtSignal(str)
    
    def __init__(self, address='localhost', port=5555, context=None):
        QThread.__init__(self)
        self._cheetah = cheetah.Cheetah(address=address, port=port, context=context)
        self._done = False
    
    def __del__(self):
        self.stop()
    
    def stop(self):
        self._done = True
        self.wait()
    
    def run(self):
        while not self._done:
            
            try:
                if self._cheetah.cheetah_connected():
                    b = 'Connected'
                else:
                    b = 'No Cheetah connection'
            except:
                b = 'No router connection'
                
            self.heartbeat.emit( b ) # self._cheetah.alive )
            self.sleep(1)

        self._done = True

class CheetahRouter(QMainWindow):
    
    def __init__(self, eventfile = None, address='localhost', port=5555):
        QMainWindow.__init__(self)
        
        self.ui = Ui_MainWindow()
        self.ui.setupUi(self)
    
        self._address = str(address)
        self._port = int(port)
        
        self._currentfile = None
        self._saved = True
        
        self._actions = [ self.ui.actionFile1, self.ui.actionFile2, self.ui.actionFile3,self.ui.actionFile4, self.ui.actionFile5 ]
        self.updateRecentActionList()
        
        self._label_connection = QLabel('Connecting...')
        self.statusBar().addPermanentWidget( self._label_connection )
        
        self.ui.command_list.addItems( [ k for k,v in cheetah.commands.iteritems()] )
        self.ui.command_list.setCurrentIndex( 0 )
        
        self._context = zmq.Context()
        self._cheetah = cheetah.Cheetah( address=address, port=port, context=self._context )
        self.thread = CheetahThread( address=address, port=port, context=self._context )
        self.thread.heartbeat.connect( self.update_connection_status )
        
        if not eventfile is None:
            if isinstance(eventfile,dict):
                self._saved = True
                pass
            else:
                self.loadFile( eventfile )
        
        self.thread.start()
    
    @pyqtSlot(bool)
    def update_connection_status(self, status):
        txt = 'status: <font color="{color}">{status}</font>'
        col = 'Green' if status=='Connected' else 'Red'
        
        self._label_connection.setText( txt.format(color=col, status=status) )
        
    @pyqtSlot()
    def load_recent(self):
        action = self.sender()
        if (action):
            self.loadFile( str(action.data().toString()) )
    
    #def parseEvents( self, d ):
        
        #seq = list( d.get('sequences', [] ) )
        #groups = list( d.get('groups', [] ) )
        
        #seq = [ validate_event_sequence(x) for x in seq ]
        ##groups = [validate_event_group(x) for x in groups ]
        
        #return seq, groups
    
    def loadFile(self, filename):
        
        try:
            with open(filename, 'r') as fid:
                d = yaml.load(fid)
                
                groups = list( d.get('groups', [] ) )
                
                self.remove_widgets()
                
                #build new widgets
                #for k in seq:
                    #self.add_event_sequence(events=k['events'], name=k['name'], autowrap=k['autowrap'])
                
                for k in groups:
                    self.add_event_group(events=k['commands'], name=k['name'])
                
        except IOError as error:
            pass
            # relay error to user in message dialog
        except yaml.error.YAMLError as error:
            pass
        else:
            self._saved = True
            self.adjustCurrentFile(filename)
    
    def adjustCurrentFile(self, filename):
        self._currentfile = filename
        
        base, tail = os.path.split( filename )
        
        self.setWindowTitle( "Cheetah Interface - " + tail + "[*]" )
        self.setWindowModified( not self._saved )
        
        settings = QSettings('FKLab','Cheetah Control')
        recentFiles = settings.value("recentFiles").toStringList()
        recentFiles.removeAll( filename )
        recentFiles.prepend( filename )
        if len(recentFiles)>5:
            recentFiles.removeLast()
        settings.setValue("recentFiles", recentFiles )
        
        self.updateRecentActionList()
    
    def updateRecentActionList(self):
        
        settings = QSettings('FKLab','Cheetah Control')
        recentFiles = settings.value("recentFiles").toStringList()
        
        n = min(len(recentFiles),5)
        
        for k in range(n):
            strippedName = QFileInfo( recentFiles[k] ).fileName()
            self._actions[k].setText( str(strippedName) )
            self._actions[k].setData( str(recentFiles[k]) )
            self._actions[k].setVisible(True)
        
        for k in range(n,5):
            self._actions[k].setVisible(False)
    
    def closeEvent(self, event):
        
        if not self._saved:
            reply = QMessageBox.question(self, 'Unsaved changes', 'Would you like to save changes before exiting?', QMessageBox.Yes, QMessageBox.No, QMessageBox.Abort )
            
            if reply==QMessageBox.Yes:
                self.Save()
            elif reply==QMessageBox.No:
                pass
            else:
                event.ignore()
                return
        
        event.accept()
    
    @pyqtSlot()
    def New(self):
        
        if not self._saved:
            reply = QMessageBox.question(self, 'Unsaved changes', 'Would you like to save changes?', QMessageBox.Yes, QMessageBox.No, QMessageBox.Abort )
            
            if reply==QMessageBox.Yes:
                self.Save()
            elif reply==QMessageBox.No:
                pass
            else:
                return
        
        self.remove_widgets()
        
        self._currentfile = None
        self._saved = True
        
        self.setWindowTitle( "Cheetah Events[*]" )
        self.setWindowModified( False )
    
    @pyqtSlot()
    def RemoveAllGroups(self):
        self.remove_widgets()
    
    @pyqtSlot()
    def Load(self):
        d = str(QtGui.QFileDialog.getOpenFileName( parent=self, caption="Open", filter="Event definition (*.yaml)" ))
        
        if len(d)>0:
            self.loadFile( d )
    
    @pyqtSlot()
    def Save(self):
        
        if self._saved:
            return
        
        if self._currentfile is None:
            self.SaveAs()
        
        self.saveFile(self._currentfile)
    
    @pyqtSlot()
    def SaveAs(self):
        d = str(QtGui.QFileDialog.getSaveFileName( parent=self, caption="Save as", filter="Event definition (*.yaml)" ))
        
        if len(d)>0:
            self.saveFile(str(d))
    
    def saveFile(self, filename):
        
        # convert events to dict
        d = dict( groups=[] )
        for k in self._event_groups:
            d['groups'].append( k.todict() )
        
        try:
            with open(filename, 'w') as fid:
                yaml.dump( d, fid )
        except IOError as (errno, strerror):
            msg = QErrorMessage()
            msg.showMessage("Unable to save to " + filename + ". I/O Error ({0}): {1}".format(errno, strerror))
            msg.exec_()
        else:
            self._saved = True
            self.adjustCurrentFile(filename)
    
    @pyqtSlot()
    def changed_command(self, index):
        self.ui.text_command.clear()
        self.ui.text_command.append(cheetah.commands.values()[index][0])
        
        self.ui.text_help.clear()
        helptext = cheetah.commands.values()[index][1]
        if isinstance(helptext, list):
            for x in helptext:
                self.ui.text_help.append( x )
        else:
            self.ui.text_help.append(helptext)
        
        self.ui.parameters.clear()
    
    @pyqtSlot()
    def submit_custom_command(self):
        
        cmd = str(self.ui.command_list.currentText())
        parm = str(self.ui.parameters.text())
        
        label, req = cheetah.commands[cmd][2]( cmd, parm )
        
        self.submit_event(req)
        
    @pyqtSlot(str)
    def submit_event(self, req):
        
        err_msg = '<font color="Red">{err_type}: {message}.</font> Failed request: {request}'
        
        try:
            reply = self._cheetah.request( *req )
        except cheetah.CheetahConnectionError as error:
            self.ui.log_messages.append( err_msg.format(err_type='Connection error', message=repr(error), request=' '.join(req)) )
        except cheetah.CheetahRequestError as error:
            self.ui.log_messages.append( err_msg.format(err_type='Request error', message=repr(error), request=' '.join(req)) )
        else:
            if len(reply)>0:
                if reply[0]=='OK':
                    self.ui.log_messages.append('<font color="Green">Request successful: </font>' + ' '.join(req))
                else:
                    self.ui.log_messages.append('<font color="Orange">Request returned with errors: </font>' + ' '.join(req))
            
            if len(reply)>1 and len(reply[1])>0:
                self.ui.log_messages.append( '<font color="Blue">Reply: ' + str(reply[1]) + '</font>' )
    
    #@pyqtSlot()
    #def new_event_sequence(self):
        #self.add_event_sequence()
        #self.changed()
    
    @pyqtSlot()
    def new_event_group(self):
        self.add_event_group()
        self.changed()
    
    #def add_event_sequence(self, events=None, name='Event Sequence', autowrap=False):
        #obj = EventSequenceWidget( events = events, name=name, autowrap=autowrap )
        #self.ui.EventSequenceLayout.addWidget( obj )
        #self._event_sequences.append(obj)
        #obj.submit_event.connect( self.submit_event )
        #obj.changed_event.connect( self.changed )
    
    def add_event_group(self, events=None, name='Event Group'):
        #obj = EventGroupWidget( events = events, name=name )
        obj = CommandGroupWidget( commands = events, name=name )
        self.ui.EventGroupLayout.insertWidget( self.ui.EventGroupLayout.count()-1, obj )
        #self._event_groups.append(obj)
        #obj.submit_event.connect( self.submit_event )
        #obj.changed_event.connect( self.changed )
        obj.submit_command.connect( self.submit_event )
        obj.changed_command.connect( self.changed )
        obj.remove_request.connect( self.remove_widget )
    
    @pyqtSlot()
    def changed(self):
        self._saved = False
        self.setWindowModified( not self._saved )
    
    def remove_widget(self):
        
        obj = self.sender()
        
        self.ui.EventGroupLayout.removeWidget(obj)
        obj.deleteLater()
    
    def remove_widgets(self):
        
        while self.ui.EventGroupLayout.count()>1:
            obj = self.ui.EventGroupLayout.takeAt(0)
            if not obj:
                break
            obj.widget().deleteLater()
            
        return

import multiprocessing

def run_ui( mainwindow, *args, **kwargs):
    
    import sys
    
    app = QApplication(sys.argv)
    app.setStyle('cleanlooks')
    
    window = mainwindow( *args, **kwargs )
    window.show()
    
    ret = app.exec_()
    
    try:
        ret = window.__retrieve_result__()
    except AttributeError:
        pass
    
    return ret

class UiExecutor:
    def __init__(self, ui):
        self._ui = ui
    
    def __call__(self, *args, **kwargs):
        return run_ui(self._ui, *args, **kwargs)
    
    def async(self, *args, **kwargs):
        pool = multiprocessing.Pool(processes=1)
        return pool.apply_async( run_ui, args=(self._ui,)+args, kwds=kwargs, callback=None )

client = UiExecutor( CheetahRouter )

if __name__ == "__main__":
    
    parser = argparse.ArgumentParser(description='Cheetah Router', formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    parser.add_argument('file', nargs='?', help='Event definition file')
    parser.add_argument('--ip', default='localhost', help='Cheetah router ip-address')
    parser.add_argument('--port', default=5555, help='Cheetah router command port')
    
    args = parser.parse_args()

    sys.exit( client( eventfile=args.file, address=args.ip, port=args.port) )
