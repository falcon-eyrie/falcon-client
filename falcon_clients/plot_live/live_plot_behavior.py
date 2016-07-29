from __future__ import division
import numpy as np
import zmq
import matplotlib
import thread
import time
import matplotlib.pyplot as plt

import live_plot_behavior_config as config

dt = np.dtype( [ ("stream",(np.uint16,1)), ("packet", np.uint64(1)),\
    ("source_ts", np.uint64 (1)), ("hardware_ts", np.uint64(1)),\
    ("serial_number", np.uint64(1)), ("linear_position",(np.float64,1)),\
    ("speed",(np.float64,1)), ("unit", (np.str_, 5) ), ("speed_sign", (np.bool, 1) )] )

finished = False

def plot_behavior_live(): 
    
    global finished    
    
    context = zmq.Context()
    socket = context.socket( zmq.SUB )
    socket.setsockopt(zmq.SUBSCRIBE, "" )
    socket.connect( "tcp://localhost:7777" )
    
    # create axes for plotting
    hAx = plt.axes();
    
    # create lists of line (one for each buffer)
    hSpeed = []
    
    for b in range(config.nbuffers):
        
        line = matplotlib.lines.Line2D([0],[0],color='green')
        hSpeed.append( line )
        hAx.add_line( line )
        
    # set fixed y-axis limits
    plt.ylim([0, config.ylim]);
    
    plt.ion()
    plt.show();
    
    buffer_index=0
    
    start_time = 0
    
    while (not finished):
        
        # get data
        data = socket.recv()
        data = np.frombuffer( data, dtype=dt )
        
        #extract time
        time = data['hardware_ts']/1e6 - start_time
        
        if ( start_time == 0 ):
            start_time = time[0]
        
        # update plot
        hSpeed[buffer_index].set_xdata( time )
        hSpeed[buffer_index].set_ydata( data['speed'] )
        
        plt.xlim( time[-1] - config.nbuffers * (time[-1] - time[0] ), time[-1] )
        
        plt.title( 'last timestamp = ' + str( time[-1] + start_time ) + ' s' )
        
        plt.ylabel('speed [cm/s]')
        plt.xlabel('time from start [s]')        
        
        plt.draw()
        plt.pause(0.001)
        
        
        buffer_index=buffer_index+1
        if buffer_index==config.nbuffers:
            buffer_index=0


def main():
    global finished
    
    thread.start_new_thread( plot_behavior_live, () )
    time.sleep( 2 )
    
    while ( not finished ):
        raw_input("\nPress any key to quit the live plotting: \n\n")
        finished = True
    

# call main
if __name__ == '__main__':
    main()
