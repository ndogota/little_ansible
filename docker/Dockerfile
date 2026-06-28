# Disposable SSH target for exercising the modules locally.
# Not meant for production use.
FROM debian:12-slim

RUN apt-get update && apt-get install -y openssh-server sudo

# Create a "debian" user in an "sshgroup" group.
RUN groupadd sshgroup && useradd -ms /bin/bash -g sshgroup debian
RUN adduser debian sudo

RUN echo 'debian:password' | chpasswd
RUN echo 'root:root' | chpasswd

# Passwordless sudo so the modules can run privileged commands in the container.
RUN echo "debian ALL=(ALL:ALL) NOPASSWD: ALL" | tee /etc/sudoers.d/debian

RUN mkdir -p /home/debian/.ssh

# Allow password authentication and key-based authentication.
RUN echo "PasswordAuthentication yes" >> /etc/ssh/sshd_config

# To use key-based auth instead, drop a public key here and mount/copy it in:
# COPY id_ed25519.pub /home/debian/.ssh/authorized_keys
# RUN chown debian:sshgroup /home/debian/.ssh/authorized_keys && chmod 600 /home/debian/.ssh/authorized_keys

# Target directories used by the copy/template examples.
RUN mkdir -p /var/www/public && chmod -R a+rwx /var/www

# sshd needs this directory to exist at runtime.
RUN mkdir -p /run/sshd

# Expose container port 22.
EXPOSE 22
CMD ["/usr/sbin/sshd", "-D"]
