import time
import pandas as pd
from fklab.io import spikeGLX
from pathlib import Path
from glob import glob
import ContinuousData
import flatbuffers
import numpy as np
import zmq
import time 

def send_data(socket, data, timestamps, fs, message_id):
    builder = flatbuffers.Builder(1024)

    nsamples = data.shape[1]
    nchannels = data.shape[0]

#    data = data.reshape(data.shape[1],  data.shape[0]).T
    reshape_data = data.reshape(data.shape[0] * data.shape[1])
    reshape_data = reshape_data.astype(np.float32)
    d = builder.CreateNumpyVector(reshape_data)

    ContinuousData.Start(builder)
    ContinuousData.AddEventCodes(builder, 0)
    ContinuousData.AddTimestamp(builder, timestamps/30000)
    ContinuousData.AddSampleNum(builder, timestamps)

    ContinuousData.AddNChannels(builder, nchannels )
    ContinuousData.AddSampleRate(builder, fs)
    ContinuousData.AddNSamples(builder, nsamples)
    ContinuousData.AddSamples(builder, d)
    ContinuousData.AddMessageId(builder, message_id)
    packaged_data =ContinuousData.End(builder)

    builder.Finish(packaged_data)
    buf = builder.Output()

    socket.send(buf)
    #print("data sent")


def stream_data():

   glx_data = spikeGLX.Glx(Path(glob(folder + "/*.imec" + str(filenr) + ".ap.bin")[0]))
   model_folder = Path("/home/chaputmarine/Documents/data/decoding_model")
   position_data = pd.read_csv(str(model_folder.joinpath("position_data.csv")))
   
   #npx_run_epochs = ta.time_map("npx",np.asarray(run_epochs))*fs
   sample_number =  120
   #st= 32*60*glx_data.sample_rate
   #st = 38337778 #Trial 1
   start = 56547773
   position_start = 15174
   npacket = 1300*6
   message_id = 0

   context = zmq.Context()
   socket = context.socket(zmq.PUB)
   socket.bind("tcp://*:%s" % 3335)

   position_socket = context.socket(zmq.PUB)
   position_socket.bind("tcp://*:%s" % 12345)

   print(start)
   data = glx_data.data[0:384, start:start+sample_number*npacket].copy()
   print(start)
   while 1:
      st = 0
      message_id=0
      x = input("ready to stream wait for key")
      if x == "q":
         break
      print(x)
      while 1:
         send_data(socket, data[:,st:st+sample_number], start+st, glx_data.sample_rate, message_id)
         #send_position_data(position_socket, position_data["x"][position_start], position_data["y"][position_start])
         if(message_id % 10 == 0):
            position_socket.send(f"1 {position_data['x'][position_start]},{position_data['y'][position_start]},{0}".encode())
            position_start += 1
         st += sample_number
#         time.sleep(0.01)
         message_id +=1
         
         if(message_id > npacket):
            break
         #time.sleep(0.1)
         time.sleep(120/30000)

if __name__ == '__main__':
    folder = "/mnt/fk-fileserver/Project_PFC/Ignacio/sessions/2021-03-08/neuropixels"
    folder = "/mnt/fk-fileserver/Project_PFC/Ignacio/sessions/2021-03-08/processed/catgt_2021-03-08_g0"
    filenr = 0
    stream_data()


