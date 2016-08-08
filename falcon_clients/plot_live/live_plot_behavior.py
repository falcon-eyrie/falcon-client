from __future__ import division
import numpy as np
import zmq
import matplotlib as mpl
import thread
import time
import matplotlib.pyplot as plt

import live_plot_behavior_config as config

dt = np.dtype( [ ("stream",(np.uint16,1)), ("packet", np.uint64(1)),\
    ("source_ts", np.uint64 (1)), ("hardware_ts", np.uint64(1)),\
    ("serial_number", np.uint64(1)), ("linear_position",(np.float64,1)),\
    ("speed",(np.float64,1)), ("unit", (np.str_, 5) ), ("speed_sign", (np.bool, 1) )] )

finished = False

mpl.rcParams['xtick.labelsize'] = 20 



def plot_behavior_live( second_stream, second_address ): 
    
    global finished
    
    context = zmq.Context()
    socket1 = context.socket( zmq.SUB )
    socket1.setsockopt(zmq.SUBSCRIBE, "" )
    socket1.connect( config.primary_address )        
    
    clip_value_speed = config.speed_ticks[-1]
    clip_value_position = config.position_ticks[-1]
    time_plot_true = np.arange( 0, config.time_history, config.sampling_period_true ) 
    time_plot_estim = np.arange( 0, config.time_history, config.sampling_period_estim ) 
    buffer_size_true = len( time_plot_true )
    buffer_size_estim = len( time_plot_estim )
    
    speed = np.zeros( buffer_size_true )
    true_position = np.zeros( buffer_size_true )  
    estim_position = np.zeros( buffer_size_estim )
    
    fig = plt.figure()
    ax1 = fig.add_subplot( 211 )
    ax2 = fig.add_subplot( 212, sharex=ax1 )
    
    ax1.set_xlabel( " Time [s] ", fontsize=15 )
    ax1.set_ylabel( " Speed\n[cm/s] ", fontsize=20, weight='bold', color='green' )       
    ax1.set_ylim( [0, config.speed_ticks[-1]] );
    ax1.set_xlim( config.time_history )
    ax1.set_yticks( config.speed_ticks )
    ax1.set_yticklabels( config.speed_ticks, weight='bold', fontsize=15 )
    ax1.grid( True,linestyle='-',color='0.75' )
    hSpeed_line = mpl.lines.Line2D( time_plot_true, speed, color='green', linewidth=1.5)
    ax1.add_line( hSpeed_line )
    
    ax2.set_xlabel( " Time [s] ", fontsize=15 )
    ax2.set_ylabel( " Linear position\n[cm] ", fontsize=20, weight='bold', color='black' )
    ax2.set_ylim( [0, config.position_ticks[-1]] );
    ax2.set_xlim( config.time_history )
    ax2.set_yticks( config.position_ticks )    
    ax2.set_yticklabels( config.position_ticks, weight='bold', fontsize=15 )    
    ax2.grid( True,linestyle='-',color='0.75' )
    hPosition_line = mpl.lines.Line2D(\
        time_plot_true, true_position, color='black', linewidth=1.5,\
        label='True' )
    hEstimPosition_line = mpl.lines.Line2D(\
        time_plot_estim, estim_position, color='red', linewidth=1.5,\
        label='Estimated' )
    ax2.add_line( hPosition_line )    
    ax2.add_line( hEstimPosition_line ) 
    
    plt.legend( loc='upper left' )
    plt.ion()
    plt.show();  
    
    previous_serial = -1    
    
    ratio_periods = config.sampling_period_estim / config.sampling_period_true    
    
    counter = 0
    
    while ( not finished ):
        
        # get data
        data1 = socket1.recv()
        data1 = np.frombuffer( data1, dtype=dt )
        
        # update data
        speed[1:] = speed[:-1]
        true_position[1:] = true_position[:-1]

        # fix data
        if data1['speed'][0] < clip_value_speed:
            speed[0] = data1['speed'][0]
        else:
            speed[0] = clip_value_speed
            
        if data1['linear_position'][0] < clip_value_position:
            true_position[0] = data1['linear_position'][0]
        else:
            true_position[0] = clip_value_position
        
        # update plot and last timestamp
        hSpeed_line.set_ydata( speed )
        hPosition_line.set_ydata( true_position )
        ax1.set_title( str( data1['hardware_ts'][0]/1e6 ) + ' s', fontsize=25 )   
        
        counter += 1
        
        # repeat all steps if seocnd stream of behavior data is present      
        if second_stream and counter >= ratio_periods:
            counter -= ratio_periods
            socket1.connect( config.secondary_address )
            data2 = socket1.recv()
            data2 = np.frombuffer( data2, dtype=dt )
            socket1.connect( config.primary_address )
            if ( not (data2['serial_number'] > previous_serial)):
                print("current serial: " + str(data2['serial_number']))
                print("previous serial: " + str(previous_serial))
            estim_position[1:] = estim_position[:-1] 
            if data2['linear_position'][0] < clip_value_position:
                estim_position[0] = data2['linear_position'][0]
            else:
                estim_position[0] = clip_value_position
            hEstimPosition_line.set_ydata( estim_position )
            previous_serial = data2['serial_number']
        
        plt.draw()
        plt.pause(0.001)    
    
    plt.close()


def main():
    global finished
    
    thread.start_new_thread( plot_behavior_live, (config.second_stream_on, config.secondary_address) )
    time.sleep( 0.5 )
    
    while ( not finished ):
        raw_input("\nPress any key to quit the live plotting: \n\n")
        finished = True


if __name__ == '__main__':
    main()
