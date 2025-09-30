import os
import struct
import numpy as np
import zlib
from pathlib import Path
import sys


exe_name = [".dat"]
def search_files(directory):
    for path in Path(directory).rglob('*'):  # 使用rglob来递归地搜索所有文件和目录
        if path.is_file() and path.suffix in exe_name:  # 确保是文件而不是目录
            print(path)
            yield path

file_name = os.path.join("10","2024-12-02", "HSFC_10000001_GENSTRA1_1280Hz_20241202001953.dat")
# with open(file_name, 'rb') as file:
#     byte_length = 4
#     for i in range(0,516,4):
#         file.seek(i)
#         byte_data = file.read(byte_length)
#         if i >=92 and i <=104:
#             bytes_float = struct.unpack('i', byte_data)[0]
#         else:
#             bytes_float = struct.unpack('f', byte_data)[0]
#         print("第"+str(i)+"字节存储的值为："+str(bytes_float))
#     print("文件指针在: "+str(i))
#     print("check in")

dtype = np.float32
# data = np.fromfile(file_name, dtype=dtype)
source_root_dir = "20"
convert_root_dir = "convert20"
for file_name in search_files(source_root_dir):
    with open(file_name, 'rb') as file:
        byte_length = 4
        for i in range(0,112,4):
            file.seek(i)
            byte_data = file.read(byte_length)
            if i >=92 and i <=104:
                bytes_float = struct.unpack('i', byte_data)[0]
            else:
                bytes_float = struct.unpack('f', byte_data)[0]
            print("第"+str(i)+"字节存储的值为："+str(bytes_float))
        file.seek(512)
        compressed_data = file.read()
        decompressed_data = zlib.decompress(compressed_data) #compressed_data#
    float_data = np.frombuffer(decompressed_data, dtype=dtype)

    new_file = Path(convert_root_dir)/file_name.relative_to(source_root_dir)#os.path.join("convert","2024-12-02", "HSFC_10000001_GENSTRA1_1280Hz_20241202001953.csv")
    new_file = new_file.with_suffix(".csv")
    directory = Path(os.path.dirname(new_file))
    directory.mkdir(parents=True, exist_ok=True)
    np.savetxt(new_file, float_data)

print("完成！")