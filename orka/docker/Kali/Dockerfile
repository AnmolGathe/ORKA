FROM kalilinux/kali-rolling

RUN apt-get update && \
    DEBIAN_FRONTEND=noninteractive apt-get install -y \
        kali-tools-top10 \
        libcap2-bin && \
    setcap -r /usr/lib/nmap/nmap && \
    apt-get clean && \
    rm -rf /var/lib/apt/lists/*