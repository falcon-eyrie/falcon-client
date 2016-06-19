# -*- coding: utf-8 -*-
"""
Created on Tue Jun 07 00:19:55 2016

@author: admin
"""

import zmq
import re
import collections


class CheetahError(StandardError):
    pass

class CheetahConnectionError(CheetahError):
    pass

class CheetahRequestError(CheetahError):
    pass

class Cheetah:
    
    def __init__(self, address='localhost', port=5555, context=None):
        self._ip_address = str(address)
        self._port = int(port)
        
        self._context = context or zmq.Context.instance()
        self._poller = zmq.Poller()
        self._request_socket = None
        
        self._connected = False
        self._connect()
    
    def _connect(self):
        if self.connected:
            return
        
        self._request_socket = self._context.socket(zmq.REQ)
        self._request_socket.connect( self.server_address )
        self._poller.register(self._request_socket, zmq.POLLIN)
        self._connected = True
        
    def _disconnect(self):
        if not self.connected:
            return
        
        self._request_socket.setsockopt(zmq.LINGER,0)
        self._request_socket.close()
        self._poller.unregister(self._request_socket)
        self._request_socket = None
        self._connected = False
    
    def _reconnect(self):
        self._disconnect()
        self._connect()
    
    def request(self,*commands,**kwargs):
        if not self._connected:
            self._connect()
        
        self._request_socket.send_multipart(commands)
        
        socks = dict(self._poller.poll(kwargs.get('timeout',5000)))
        if socks.get(self._request_socket) == zmq.POLLIN:
            reply = self._request_socket.recv_multipart()
        else:
            self._disconnect()
            raise CheetahConnectionError('Cheetah ZMQ Router is not online.')
        
        return reply
    
    @property
    def connected(self):
        return self._connected
    
    @property
    def ip_address(self):
        return self._ip_address
    
    @ip_address.setter
    def ip_address(self, value):
        self._ip_adress = str(value)
        self._reconnect()
    
    @property
    def port(self):
        return self._port
    
    @port.setter
    def port(self, value):
        self._port = int(value)
        self._reconnect()
    
    @property
    def alive(self):
        try:
            self.request('heart', timeout=300)
        except:
            return False
       
        return True
    
    @property
    def server_address(self):
        return "tcp://{ip}:{port}".format(ip=self._ip_address, port=self._port)
    
    def command(self, cmd):
        cmd = "-" + str(cmd)
        reply = self.request('command', cmd);
        
        if reply[0]=="OK":
            return reply[1] or None
        else:
            raise CheetahRequestError( reply[1] or "Unspecified error." )
        
    def event(self, eventstring, ttl=0, eventid=0, timestamp=(2**64)-1):
        reply = self.request('event', eventstring, str(int(ttl)), str(int(eventid)), str(long(timestamp)));
        
        if reply[0]=="OK":
            return reply[1] or None
        else:
            raise CheetahRequestError( reply[1] or "Unspecified error." )
    
    def cheetah_connect(self):
        reply = self.request('connect')
        if reply[0] == "OK":
            return True
        else:
            raise CheetahRequestError( reply[1] or "Unspecified error." )
        
    def cheetah_disconnect(self):
        reply = self.request('disconnect')
        if reply[0] == "OK":
            return True
        else:
            raise CheetahRequestError( reply[1] or "Unspecified error." )
            
    def cheetah_connected(self):
        return self.request('connected', timeout=1000)[0]=="true";
    
    def start_streaming(self, streamid ):
        reply = self.request('stream','start',str(streamid))
        
        if reply[0]=="OK":
            return True
        else:
            raise CheetahRequestError( reply[1] )
    
    def stop_streaming(self, streamid=None):
        if streamid is None:
            reply = self.request('stream', 'stop');
        else:
            reply = self.request('stream', 'stop', str(streamid));
    
        if reply[0]=="OK":
            return True
        else:
            raise CheetahRequestError( reply[1] )
    
def _event_request( cmd, param='' ):
    
    m = re.match( '"([^"]+)"', param )
    
    if (m):
        event = m.groups()[0]
        param = param[m.end():]
    else:
        event = param.split(' ', 1)
        if len(event)==1:
            event = event[0]
            param = ''
        else:
            event, param = event
    
    param = param.split()
    
    request = ['event', event] + param
    
    return event, request
    
def _command_request( cmd, param='' ):
    
    request = ['command', ' '.join( [ '-' + cmd.replace(' ', ''), param ] )]
    
    return cmd, request
    
def _stream_request( cmd, param='' ):
    
    _, subcmd = cmd.split()
    
    request = ['stream', subcmd.lower(), param]
    
    cmd = subcmd.lower() + " streaming " + param
    
    return  cmd, request


commands = collections.OrderedDict(
        [ ['Event', ('Sends event string to Cheetah.', ['<event string> <TTL> <ID> <timestamp>', 'help text'], _event_request)],
          ['Start Acquisition', ('Starts data acquisition in Cheetah.', '', _command_request)],
          ['Stop Acquisition', ('Stops data acquisition in Cheetah.', '', _command_request)],
          ['Start Recording', ('Start saving to files.', '(no parameter)', _command_request)],
          ['Stop Recording', ('Stop savinf to files.', '(no parameter)', _command_request)],
          ['Stream Start', ('Starts streaming a data entity.', ['<stream ID>', 'The stream ID is the name of the Cheetah object (or entity) to stream.'], _stream_request) ],
          ['Stream Stop', ('Stops streaming a data entity.', ['<stream ID>', 'The stream ID is the name of the Cheetah object (or entity) to stop streaming.'], _stream_request) ],
          #['Delay', ('Temporarily pause command processing.', '<milliseconds>', _command_request)],
          ['Get Cheetah Build Date', ('Retrieve build date of Cheetah program.', '(no parameters)', _command_request)],
          ['Get Application Name', ('Retrieve server application name.', '(no parameters)', _command_request)],
          ['Get Create New Files Per Recording', ('Retrieve setting.', '(no parameters)', _command_request)],
          #['Get DAS Build Number', ('Retrieve Cheetah build number', '(no parameters)', _command_request)],
          ['Get DAS Objects', ('Retrieve list of objects.', '(no parameters)', _command_request)],
          ['Get DAS State', ('Retrieve data acquisition state.', '(no parameters)', _command_request)],
          ['Get DAS Version Number', ('Retrieve Cheetah version number.', '(no parameters)', _command_request)],
          ['Get Data Directory', ('Retrieve current data directory.', '(no parameters)', _command_request)],
          ['Get Log File Path', ('Retrieve current path for log file.', '(no parameters)', _command_request)],
          ['Get Max File Length', ('Retrieve maximum recording time (hours) for a data file.', '(no parameters)', _command_request)],
          #['Get Session Name', ('Retrieve current session name.', '(no parameters)', _command_request)],
          ['Get Session UUID', ('Retrieve current session unique identifier.', '(no parameters)', _command_request)],
          #['Get Subject', ('Retrieve current subject identifier.', '(no parameters)', _command_request)],
          #['Get Subject Information Directory', ('Retrieve current subject information directory.', '(no parameters)', _command_request)],
          #['Get System Identifier', ('Retrieve current system identifier.', '(no parameters)', _command_request)],
          ['Get Timestamp', ('Retrieve current timestamp.', '(no parameters)', _command_request)],
          ['Log Message', ('Logs message to current Cheetah logfile.', ['<message type> <message>', 'Message type is one of Fatal, Error, Warning, Notice or Data. The message itself must be between double quotes.'], _command_request)],
          #['Process Configuration File', ('Process specified configuration file.', '<file name>', _command_request)],
          #['Set Create New Files Per Recording', ('Set if new data files are created for each recording.', '<boolean value>', _command_request)],
          ['Set Data Directory', ('Set base directory for all created files.', ['<directory path>', 'Full path to the base data directory.'], _command_request)],
          ['Set Log File', ('Set file for system messages.', ['<file name>', 'File name relative to current data directory, or full file name in existing path.'], _command_request)],
          ['Set Max File Length', ('Set maximum time (hours) a data file can hold.', ['<value>', 'Maximum duration in hours.'], _command_request)],
          #['Set System Identifier', ('Set the system identifier string for the current session.', '<system ID>', _command_request)],
          #['Set Dialog Position', ('Set position of permanent Cheetah dialog.', '<dialog> <x> <y>', _command_request)],
          #['Set Dialog Visible', ('Set visibility of permanent Cheetah dialog', '<dialog> <visible>', _command_request)],
          #['Set System Status Message Filter', ('Set filter for visibility of status messages.', '<message type> <value>', _command_request)],
          #['Set System Status Show Details', ('Set visibility of details in System Status dialog.', '<show>', _command_request)],
          #['Add DRS Board', ('Add DRS board.', '<slot number>', _command_request)], # not necessary for DigiLynx systems
          #['Create Hardware SubSystem', ('One time setting of acquisition hardware.', '<name> <type> <fs> <command IP> <command port> <data IP> <data port>', _command_request)],
          #['Get DSP Delay Compensation Enabled', ('Retrieve current value for delay compensation', '(no parameter)', _command_request)],
          ['Get Hardware SubSystem Information', ('Retrieve harddware system properties.', ['<name>', 'Name of the hardware subsystem.'], _command_request)],
          ['Get Min Max Input Range', ('Retrieve minimum and maximum input range.', ['<name>', 'Name of the hardware subsytem.'], _command_request)],
          #['Get Raw Data File', ('Retrieve raw data file name and location.', '<name>', _command_request)],
          ['Get Sample Frequency', ('Retrieve hardware system sample frequency.', ['<name>', 'Name of the hardware subsystem.'], _command_request)],
          #['Set Dma Buffers', ('Create DMA buffers to store data from hardware system.', '<name> <buffer count> <buffer size>', _command_request)],
          #['Set DSP Delay Compensation Enabled', ('Set value for filter delay compensation.', '<value>', _command_request)],
          #['Set Raw Data File', ('Set raw data file name and location.', '<name> <file name>', _command_request)],
          #['Set Continuous Raw Data File Playback', ('', '<subsystem> <value>', _command_request)],
          #['Set Raw Data File Playback Timestamp', ('', '<subsystem> <timestamp>', _command_request)],
          #['Get NetCom Data Buffer Size', ('Retrieve NetCom ringbuffer size for acquisition entitity.', '<entity>', _command_request)],
          #['Set NetCom Data Buffer Size', ('Set NetCom ringbuffer size for acquisition entity.', '<entity> <buffer size>', _command_request)],
          #['Set NetCom Data Buffering', ('Enable Netcom record buffering.', '<enabled>', _command_request)],
          #['Digital IO Ttl Pulse', ('Generate TTL pulse.', '<device> <port> <bit> <pulse type>', _command_request)],
          ['Get Digital IO Board List', ('Retrieve list of digital IO boards in system.', '(no parameter)', _command_request)],
          #['Get Digital IO Events Enabled', ('Retrieve current state of TTL event generation.', '<device> <port>', _command_request)],
          #['Get Digital IO Port String', ('Retrieve current state of all bits on IO port.', '<device> <port>', _command_request)],
          #['Get Digital IO Port Value', ('Retrieve current state of IO port.', '<device> <port>', _command_request)],
          #['Get Digital IO Pulse Duration', ('Retrieve current TTL pulse duration for specified port.', '<device> <port>', _command_request)],
          #['Get Digital IO Use Strobe Bit', ('Retrieve current strobe bit enabled state.', '<device> <port>', _command_request)],
          #['Set Digital IO Bit', ('Set state of specified IO bit.', '<device< <port> <bit> <state>', _command_request)],
          #['Set Digital IO Events Enabled', ('Set events enabled for specified port.', '<device> <port> <enabled>', _command_request)],
          #['Set Digital IO Input Scan Delay', ('Set delay between IO input scans', '<device> <delay>', _command_request)],
          #['Set Digital IO Port Direction', ('Set direction for specified port.', '<device> <port> <direction>', _command_request)],
          #['Set Digital IO Port String', ('Set state of all bits on IO port.', '<device> <port> <value>', _command_request)],
          #['Set Digital IO Port Value', ('Set state of IO port.', '<device> <port> <value>', _command_request)],
          #['Set Digital IO Pulse Duration', ('Set TTL pulse duration for specified port.', '<device> <port> <duration>', _command_request)],
          #['Set Digital IO Use Strobe Bit', ('Set strobe bit.', '<device> <port> <value>', _command_request)],
          #['Set Spike TTL Response', ('Set cell number that triggers TTL pulse.', '<entity> <cell> <device> <port> <bit>', _command_request)],
          #['Set TTL Input Response', ('Set TTL input that triggers TTL output pulse.', '<input device> <input port> <output device> <output port> <output bit>', _command_request)],
          #['Set Audio Mute', ('Mute audio channel.', '<device> <channel> <mute>', _command_request)],
          #['Set Audio Source', ('Set acquisition entity heard through specified audio channel', '<device> <channel> <entity>', _command_request)],
          #['Set Audio Stream Enabled', ('Enables specified audio stream.', '<device> <channel> <stream> <enable>', _command_request)],
          #['Set Audio Volume', ('Set volume for specified audio channel.', '<device> <channel> <volume>', _command_request)],
          #['Set Event Display TTL Value Format', ('Set format of TTL values in event display.', '<format>', _command_request)],
          #['Set Event String Immediate Mode', ('Set mode of timestamping for manual events.', '<value>', _command_request)],
          #['Get Data File', ('Retrieve data file for specified entity', '<entity>', _command_request)],
          #['RemoveNamedTTLEvent', ('Remove custom event string for named TTL event.', '<device> <port> <bit>', _command_request)],
          #['Set Data File', ('Set data file for specified entity.', '<entity> <file name>', _command_request)],
          #['Set Disk Write Enabled', ('Enable disk writing for specified entity.', '<entity> <value>', _command_request)],
          #['Set Named TTL Event', ('Set custom event string for TTL bit.', '<device> <port> <bit> <event string>', _command_request)],
          #['Set Show Direction Arrow', ('Set visibility of direction arrow.', '<window> <value>', _command_request)],
          #['Set Show Position Cross', ('Set visibility of position cross overlay.', '<window> <value>', _command_request)],
          #['Add Plot', ('Add new plot to window.', '<window> <entity>', _command_request)],
          #['Create Plot Window', ('Create a new plot window.', '<type> <name>', _command_request)], #only via config file
          #['Set Plot Window Frozen', ('Pause window.', '<name> <frozen>', _command_request)],
          #['Set Plot Window Overlay', ('Set plot window overlay mode.', '<name> <value>', _command_request)],
          #['Set Plot Window Plot Type', ('Set plot type used in window.', '<name> <plot type>', _command_request)],
          #['Set Plot Window Position', ('Set position and size of plot window.', '<name> <x> <y> <width> <height>', _command_request)],
          #['Set Blue Threshold Enabled', ('Enable blue threshold.', '<tracker> <value>', _command_request)],
          #['Set Blue Threshold', ('Set blue threshold.', '<tracker> <value>', _command_request)],
          #['Set Camera Delay Enabled', ('Enable static camera delay.', '<tracker> <value>', _command_request)],
          #['Set Camera Delay', ('Set static camera delay.', '<tracker> <value>', _command_request)],
          #['Set Field Estimation Enabled', ('Enable field processing of video frames.', '<tracker> <value>', _command_request)],
          #['Set Green Threshold Enabled', ('Enable green threshold.', '<tracker> <value>', _command_request)],
          #['Set Green Threshold', ('Set green threshold.', '<tracker> <value>', _command_request)],
          #['Set Red Threshold Enabled', ('Enable red threshold.', '<tracker> <value>', _command_request)],
          #['Set Red Threshold', ('Set red threshold.', '<tracker> <value>', _command_request)],
          #['Set Head Direction Offset', ('Adjust head angle for tracking LEDs.', '<tracker> <value>', _command_request)],
          #['Set Intensity Threshold Enabled', ('Enable intensity threshold.', '<tracker> <value>', _command_request)],
          #['Set Intensity Threshold', ('Set intensity threshold.', '<tracker> <value>', _command_request)],
          #['Set Led Color', ('Set color of LED for tracker.', '<tracker> <LED> <color>', _command_request)],
          #['Set Target Radius', ('Set target radius for tracking.', '<tracker> <value>', _command_request)],
          #['Set Video Tracking Mode', ('Set mode of tracking.', '<tracker> <mode>', _command_request)],
          #['Create Video Tracker', ('Create video tracker device', '<name>', _command_request)],
          #['Set Analog Video Format', ('Set analog video format of tracker.', '<tracker> <format>', _command_request)],
          #['Set Brightness', ('Set brightness level.', '<tracker> <value>', _command_request)],
          #['Set Contrast', ('Set contrast level.', '<tracker> <value>', _command_request)],
          #['Set Gamma', ('Set gamma level.', '<tracker> <value>', _command_request)],
          #['Set Hue', ('Set hue level.', '<tracker> <value>', _command_request)],
          #['Set Saturation', ('Set saturation level.', '<tracker> <value>', _command_request)],
          #['Set Sharpness', ('Set sharpness level.', '<tracker> <value>', _command_request)],
          #['Set Video File Output', ('Set up live video recording.', '<tracker> <output file name>', _command_request)],
          #['Set Video File Output Enabled', ('Enable video file output.', '<tracker> <value>', _command_request)],
          #['Set Video Input', ('Set video input mode.', '<tracker> <input>', _command_request)],
          #['Set Video Resolution', ('Set video resolution.', '<tracker> <width> <height>', _command_request)],
          #['Set Cluster Display', ('', '<window> <entity> <cluster> <value>', _command_request)],
          #['Set Feature Plot Sources', ('', '<window> <entity> <plot> <x source> <y source>', _command_request)],
          #['Set Feature Plot View', ('', '<window> <entity> <plot> <left> <top> <right> <bottom>', _command_request)],
          #['Set Plot Enabled', ('', '<window> <entity> <enabled>', _command_request)],
          #['Set Plot Label', ('', '<window> <entity> <value>', _command_request)],
          #['Set Plot Window Current Plot', ('', '<window> <entity>', _command_request)],
          #['Set Plot Window Maximize View', ('', '<window> <maximized>', _command_request)],
          #['Set Plot Window Number Feature Plots Maximized View', ('', '<window> <value>', _command_request)],
          #['Set Plot Window Number Feature Plots Normal View', ('', '<window> <value>', _command_request)],
          #['Set Plot Window Show Icons', ('', '<window> <value>', _command_request)],
          #['Set Plot Window Show Text Values', ('', '<window> <value>', _command_request)],
          #['Set Plot Window Show Title Bar', ('', '<window> <value>', _command_request)],
          #['Clear Clusters', ('', '<entity>', _command_request)],
          #['Create Spike Acq Ent', ('', '<name> <hardware system> <channel count>', _command_request)],
          #['Get Acq Ent Reference', ('', '<entity>', _command_request)],
          #['Get Voltage Conversion', ('', '<entity>', _command_request)],
          #['Get AD Gain', ('', '<entity>', _command_request)],
          #['Get AD Range', ('', '<entity>', _command_request)],
          #['Get Acq Ent Processing Enabled', ('', '<entity>', _command_request)],
          #['Get Amplifier Gain', ('', '<entity>', _command_request)],
          #['Get Analog High Cut Frequency', ('', '<entity>', _command_request)],
          #['Get Analog Low Cut Frequency', ('', '<entity>', _command_request)],
          #['Get Channel Number', ('', '<entity>', _command_request)],
          #['Get Disk Write Enabled', ('', '<entity>', _command_request)],
          #['Get Dsp High Cut Filter Enabled', ('', '<entity>', _command_request)],
          #['Get Dsp High Cut Frequency', ('', '<entity>', _command_request)],
          #['Get Dsp High Cut Number Taps', ('', '<entity>', _command_request)],
          #['Get Dsp Low Cut Filter Enabled', ('', '<entity>', _command_request)],
          #['Get Dsp Low Cut Frequency', ('', '<entity>', _command_request)],
          #['Get Dsp Low Cut Number Taps', ('', '<entity>', _command_request)],
          #['Get Input Inverted', ('', '<entity>', _command_request)],
          #['Get Input Range', ('', '<entity>', _command_request)],
          #['Get Sample Frequency', ('', '<entity>', _command_request)],
          #['Get Spike Alignment Point', ('', '<entity>', _command_request)],
          #['Get Spike Cell Firing Count', ('', '<entity> <cell>', _command_request)],
          #['Get Spike Detection Type', ('', '<entity>', _command_request)],
          #['Get Spike Dual Thresholding', ('', '<entity>', _command_request)],
          #['Get Spike Retrigger Time', ('', '<entity>', _command_request)],
          #['Get Spike Slope', ('', '<entity> <channel>', _command_request)],
          #['Get Spike Threshold', ('', '<entity>', _command_request)],
          #['Get SubChannel Enabled', ('', '<entity>', _command_request)],
          #['Get SubSampling Interleave', ('', '<entity>', _command_request)],
          #['Get Waveform Feature', ('', '<entity> <feature>', _command_request)],
          #['Set AD Gain', ('', '<entity> <gain>', _command_request)],
          #['Set Acq Ent Processing Enabled', ('', '<entity> <value>', _command_request)],
          #['Set Acq Ent Reference', ('', '<entity> <reference>', _command_request)],
          #['Set Amplifier Gain', ('', '<entity> <gain> ...', _command_request)],
          #['Set Analog High Cut Frequency', ('', '<entity> <frequency>', _command_request)],
          #['Set Analog Low Cut Frequency', ('', '<entity> <frequency>', _command_request)],
          #['Set Channel Number', ('', '<entity> <channel> ...', _command_request)],
          #['Set Cluster Boundary', ('', '<entity> <cell> <boundary type> <values>', _command_request)],
          #['Set Disk Write Enabled', ('', '<entity> <value>', _command_request)],
          #['Set Dsp High Cut Filter Enabled', ('', '<entity> <value>', _command_request)],
          #['Set Dsp High Cut Frequency', ('', '<entity> <value>', _command_request)],
          #['Set Dsp High Cut Number Taps', ('', '<entity> <value>', _command_request)],
          #['Set Dsp Low Cut Filter Enabled', ('', '<entity> <value>', _command_request)],
          #['Set Dsp Low Cut Frequency', ('', '<entity> <value>', _command_request)],
          #['Set Dsp Low Cut Number Taps', ('', '<entity> <value>', _command_request)],
          #['Set Input Inverted', ('', '<entity> <value>', _command_request)],
          #['Set Input Range', ('', '<entity> <value> ...', _command_request)],
          #['Set Spike Alignment Point', ('', '<entity> <value>', _command_request)],
          #['Set Spike Detection Type', ('', '<entity> <type>', _command_request)],
          #['Set Spike Dual Thresholding', ('', '<entity> <value>', _command_request)],
          #['Set Spike Retrigger Time', ('', '<entity> <value>', _command_request)],
          #['Set Spike Slope', ('', '<entity> <channel> <voltage change> <time change>', _command_request)],
          #['Set Spike Threshold', ('', '<entity> <value> ...', _command_request)],
          #['Set SubChannel Enabled', ('', '<entity> <channel> <enabled>', _command_request)],
          #['Set SubSampling Interleave', ('', '<entity> <value>', _command_request)],
          #['Set Waveform Feature', ('', '<entity> <feature name> <feature index> <channel> <index range> <scaling factor> ...', _command_request)],
          #['Set Plot Waveform Color', ('', '<window> <entity> <red> <green> <blue>', _command_request)],
          #['Set Time Plot Zoom Factor', ('', '<window> <entity> <zoom>', _command_request)],
          #['Set Plot Window Background Color', ('', '<window> <red> <green> <blue>', _command_request)],
          #['Set Plot Window History Timeframe', ('', '<window> <value>', _command_request)],
          #['Set Plot Window Show Grid Lines', ('', '<window> <show>', _command_request)],
          #['Set Plot Window Spread Type', ('', '<window> <spread type>', _command_request)],
          #['Set Plot Window Timeframe' ('', '<window> <value>', _command_request)],
          #['Set Plot Auto Scale', ('', '<window> <entity> <enabled>', _command_request)],
          #['Set Plot Min Frequency', ('', '<window> <entity> <value>', _command_request)],
          #['Set Plot Max Frequency', ('', '<window> <entity> <value>', _command_request)],
          #['Set Plot Min Voltage', ('', '<window> <entity> <value>', _command_request)],
          #['Set Plot Max Voltage', ('', '<window> <entity> <value>', _command_request)],
          #['Calculate CSC Measurement Data', ('', '<timeframe>', _command_request)],
          #['Create Csc Acq Ent', ('', '<entity name> <hardware system>', _command_request)],
        ] ) 

import numpy as np

# data type for event records
event_type = np.dtype( [('stx',np.int16),
                ('pktid',np.int16),
                ('datasize',np.int16),
                ('timestamp',np.uint64),
                ('eventid',np.int16),
                ('ttl',np.int16),
                ('crc',np.int16),
                ('dummy1',np.int16),
                ('dummy2',np.int16),
                ('extra',(np.int32,8)),
                ('eventstring','S128')] )

video_type = np.dtype( [('stx',np.uint16),
                        ('id',np.uint16),
                        ('datasize',np.uint16),
                        ('timestamp',np.uint64),
                        ('points',(np.uint32,400)),
                        ('crc',np.int16),
                        ('x', np.int32),
                        ('y', np.int32),
                        ('angle',np.int32),
                        ('targets',(np.int32,50))] )

tt_type = np.dtype( [('timestamp',np.uint64),
                     ('scnumber',np.uint32), 
                     ('cellnumber',np.uint32),
                     ('params',(np.uint32,8)),
                     ('data',(np.int32,(32,4)))] )
                     
csc_type = np.dtype( [('timestamp',np.uint64), 
                      ('channelnumber',np.uint32), 
                      ('samplefreq',np.uint32),
                      ('numvalidsamples',np.uint32), 
                      ('samples', (np.int16,512))] )

