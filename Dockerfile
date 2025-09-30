# FROM ubuntu:20.04

# FROM python:3.12.9

# 阶段1：构建环境（安装编译工具并编译 Python）
FROM ubuntu:20.04 as builder

# RUN apt-key adv --keyserver keyserver.ubuntu.com --recv-keys 3B4FE6ACC0B21F32

# 替换为阿里云镜像源
# COPY ./sources.list /etc/apt/

# RUN sed -i 's|http://archive.ubuntu.com|https://mirrors.aliyun.com|g' /etc/apt/sources.list \
#     && sed -i 's|http://security.ubuntu.com|https://mirrors.aliyun.com|g' /etc/apt/sources.list

RUN sed -i 's/archive.ubuntu.com/mirrors.cloud.tencent.com\/ubuntu\//g' /etc/apt/sources.list && \
    sed -i 's/security.ubuntu.com/mirrors.cloud.tencent.com\/ubuntu\//g' /etc/apt/sources.list

# 安装编译依赖， # 固定 libc6 版本  # 固定 zlib1g 版本
# 2. 强制修复基础依赖（关键步骤）
RUN apt-get update  
    # && \
    # apt-get install -y --fix-broken && \
    # apt-get install -y --allow-downgrades \
    # apt-get install -y \
    # libapt-pkg5.0 \
    # libparse-debianchangelog-perl \
    # apt-get install  aptitude
#     libc6=2.31-0ubuntu9.2 \
#     libc6-dev=2.31-0ubuntu9.2 \
#     libc-dev-bin=2.31-0ubuntu9.2 \
#     zlib1g=1:1.2.11.dfsg-2ubuntu1.3 \
#     zlib1g-dev=1:1.2.11.dfsg-2ubuntu1.3 \
#     dpkg-dev=1.19.7ubuntu3.2 \
#     libdpkg-perl=1.19.7ubuntu3.2 \
#     perl=5.30.0-9ubuntu0.2


# 3. 安装完整开发工具链
RUN apt-get install -y \
    dpkg \
    wget \
    build-essential \
    zlib1g-dev \
    libncurses5-dev \
    libgdbm-dev \
    libnss3-dev \
    libssl-dev \
    libsqlite3-dev \
    libreadline-dev \
    libffi-dev \
    curl \
    ca-certificates \
    openssl \
    vim \
    git \
    && update-ca-certificates 
    # && rm -rf /var/lib/apt/lists/*


# 下载并编译 Python 3.12.9
RUN wget https://www.python.org/ftp/python/3.12.9/Python-3.12.9.tgz \
    && tar -xzf Python-3.12.9.tgz \
    && cd Python-3.12.9 \
    && ./configure --enable-optimizations --enable-shared --prefix=/opt/python3.12 \
    && make -j $(nproc) \
    && make install \
    && cd .. 
    # && rm -rf Python-3.12.9


# 添加到 PATH
ENV PATH="/opt/python3.12/bin:${PATH}"
ENV LD_LIBRARY_PATH="/opt/python3.12/lib:${LD_LIBRARY_PATH}"


# # 安装 pip
# RUN /opt/python3.12/bin/python3.12 -m ensurepip --upgrade
# 显式安装 pip（替代 ensurepip）
RUN /opt/python3.12/bin/python3.12 -m pip install --upgrade pip

# 阶段2：生产镜像（仅复制必要文件）
# FROM ubuntu:20.04

# 从 builder 阶段复制 Python 和 pip
# COPY --from=builder /opt/python3.12 /opt/python3.12






# RUN cp /usr/share/zoneinfo/Asia/Shanghai /etc/localtime

RUN mkdir /BEARLLM

COPY ./requirements.txt /BEARLLM/



RUN cd /BEARLLM


# RUN echo "==> Install apt-get ..."  && \
#     apt-get update && \
#     apt-get install -y python3-pip libgomp1 gcc vim ttf-wqy-zenhei

# 显示 Ubuntu 版本 echo "Ubuntu Version: $(cat /etc/os-release | grep "VERSION_ID" | cut -d '"' -f 2)"
RUN cat /etc/os-release | grep "VERSION_ID" 
# 显示 Python 版本
RUN python3 --version
# 显示 pip 版本
RUN python3 -m pip --version

RUN echo "==> install pyinstaller..." && \
    python3 -m pip install pyinstaller

RUN echo "==> install requirements.txt..." && \
    cd /BEARLLM && \
    pwd && \
    ls && \
    python3 -m pip install -r requirements.txt



# RUN echo "==> Install..."  && \
#     apt-get update && \
#     apt-get install -y python3-pip libgomp1 gcc vim ttf-wqy-zenhei && \
#     pip3 install -i https://mirrors.aliyun.com/pypi/simple --no-cache-dir --upgrade pip && \
#     pip3 install -i https://mirrors.aliyun.com/pypi/simple gunicorn gevent && \
#     pip3 install xgboost==2.0.3 && \ 
#     pip3 install --no-cache-dir -r /src/requirements.txt -i http://mirrors.aliyun.com/pypi/simple --trusted-host mirrors.aliyun.com

WORKDIR /BEARLLM
# 生成 .spec 文件（首次运行）
COPY . /BEARLLM
# CMD ["cd", "/"]
CMD /bin/bash

# RUN cd /src && \
#     pyinstaller --name=DEMO run_demo.py


# # 二次构建：手动编辑 .spec 文件后重新打包, .spec来自外部
# # COPY ./my_run_demo.spec /src/
# # RUN cd /src && \
# #     pyinstaller my_run_demo.spec

# RUN mkdir /output/
# RUN cp -r /src/dist/* /output/

# WORKDIR /output
# CMD ["./output/run_demo"]