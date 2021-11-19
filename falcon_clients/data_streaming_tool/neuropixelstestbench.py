import time

from fklab.io import spikeGLX
from pathlib import Path
from glob import glob
import ContinuousData
import flatbuffers
import numpy as np
import zmq

def send_data(socket, data, timestamps, fs, message_id):
    builder = flatbuffers.Builder(1024)

    nsamples = data.shape[1]
    nchannels = data.shape[0]

#    data = data.reshape(data.shape[1],  data.shape[0]).T
    reshape_data = data.reshape(data.shape[0] * data.shape[1])
    reshape_data = reshape_data.astype(np.float32)
    d = builder.CreateNumpyVector(reshape_data)

    ContinuousData.Start(builder)
    print(timestamps)
    ContinuousData.AddTimestamp(builder, timestamps)

    ContinuousData.AddNChannels(builder, nchannels )
    ContinuousData.AddSampleRate(builder, fs)
    ContinuousData.AddNSamples(builder, nsamples)

    ContinuousData.AddSamples(builder, d)
    ContinuousData.AddMessageId(builder, message_id)
    packaged_data =ContinuousData.End(builder)

    builder.Finish(packaged_data)
    buf = builder.Output()

    socket.send(buf)
    print("data sent")


def stream_data():

   glx_data = spikeGLX.Glx(Path(glob(folder + "/*.imec" + str(filenr) + ".ap.bin")[0]))

   sample_number = 10
   st= 37882480
   en=st + sample_number
   message_id = 0

   context = zmq.Context()
   socket = context.socket(zmq.PUB)
   socket.bind("tcp://*:%s" % 3335)
   time.sleep(0.5)
   while 1:
       data = glx_data.data[0:384, st:en]
       send_data(socket, data, st, glx_data.sample_rate, message_id)
       st=en
       en+=sample_number
       message_id +=1
       time.sleep(0.1)
       #time.sleep(sample_number/glx_data.sample_rate)

if __name__ == '__main__':
    folder = "/mnt/fk-fileserver/Project_PFC/Felix/sessions/2020-11-07/processed/catgt_2020-11-07_g0"
    filenr = 0
    stream_data()


