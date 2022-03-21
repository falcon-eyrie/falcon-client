
import numpy as np
import h5py as h5
import yaml
import ast
import glob
import pandas as pd
import scipy
from pathlib import Path


def read_yaml_header( stream ):
    """Reads YAML header from stream.
    
    Parameters
    ----------
    stream : open file
    
    Returns
    -------
    header : YAML node
    headersize
    
    """
    
    s = stream.read(4)
    if (s.decode()!="---\n"):
        raise Exception("Invalid yaml header")
    
    header = ""
    s=b""
    while ( s.decode()!="...\n" ):
        header += s.decode()
        s = stream.readline()
    return yaml.safe_load(header), stream.tell()


def data_description_to_dtype( desc ):
    """Converts data description string to numpy stype.
    
    Parameters
    ----------
    desc : string
    
    Returns
    -------
    dtype
    
    """
    
    dt = []
    
    for field in desc:
        
        parts = field.split(" ")
        
        if len(parts)!=3:
            raise Exception("Invalid field description")
        
        if parts[1]=='string': parts[1]='str'
        
        parts[2] = parts[2].replace('[','(').replace(']',')')
        dt.append( (parts[0], (getattr(np,parts[1]),ast.literal_eval(parts[2]))) )
    return np.dtype( dt )


def load_file( filename ):
    """Loads data from serialized Falcon data file.
    
    Parameters
    ----------
    filename : string
    
    Returns
    -------
    data : YAML node or numpy array;
    
    header : YAML node
    
    """
    
    with open( filename, 'rb' ) as fid:
        
        #load header
        header, headersize = read_yaml_header( fid )
        
        if header["encoding"]=="BINARY":
            dt = data_description_to_dtype( header["data"] )
            data = np.memmap( filename, dtype=dt, mode='r', offset=headersize )
        elif header["encoding"]=="YAML":
            data = yaml.safe_load( fid )
        else:
            raise Exception("Unknown encoding")
        
    return data, header

def read_yaml_data(data):
    hdw = []
    src = []
    for packet in data:
        hdw.append(packet["data"]["hardware_ts"])
        src.append(packet["data"]["source_ts"])
    return np.array(hdw), np.array(src)
 
