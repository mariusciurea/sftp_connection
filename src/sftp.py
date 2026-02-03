"""SFTP connection with paramiko"""

import paramiko


class SSH:
    def __init__(self, hostname: str, username: str, password: str, *,  port=22, timeout=10, allow_unknown_hosts=True):
        self.hostname = hostname
        self.__username = username
        self.__password = password
        self.port = port
        self.timeout = timeout
        self.allow_unknown_hosts = allow_unknown_hosts
        self._ssh = None
    """SSH connection with paramiko"""


    def __enter__(self):
        self.connect()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close_connection()

    def connect(self) -> None:
        if self._ssh:
            return # already connected

        client = paramiko.SSHClient()

        if self.allow_unknown_hosts:
            client.set_missing_host_key_policy(paramiko.MissingHostKeyPolicy())

        client.connect(
            hostname=self.hostname,
            username=self.__username,
            password=self.__password,
            port=self.port,
            timeout=self.timeout,
        )
        self._ssh = client

    def close_connection(self):
        if self._ssh is not None:
            self._ssh.close()
            self._ssh = None


    @property
    def client(self):
        return self._ssh


class SFTP:
    def __init__(self, ssh: SSH):
        self._ssh = ssh
        self._sftp = None

    def __enter__(self):
        self.connect()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close_connection()

    def connect(self) -> None:
        if self._sftp:
            return # already connected
        if self._ssh.client is None:
            raise RuntimeError("There is no SSH connection")
        self._sftp = self._ssh.client.open_sftp()

    def close_connection(self):
        if self._sftp is not None:
            self._sftp.close()
            self._sftp = None


    def listdir(self, path="."):
        self.ensure_connected()
        return self._sftp.listdir(path)
    
    def ensure_connected(self):
        if self._sftp is None:
            self.connect()
            return
        try:
            self._sftp.listdir(".")
        except Exception:
            self.close_connection()
            self.connect()
    
    @property
    def sftpclient(self):
        return self._sftp


    def read_text(self, remote_file: str) -> str:
            """Read text from remote file"""

            self.ensure_connected()
            with self._sftp.open(remote_file, mode="r") as fr:
                data = fr.read()
                return data.decode()


if __name__ == '__main__':

    with SSH("localhost", "dvg_v", "password", port=22, timeout=20) as ssh:
        with SFTP(ssh) as sftp:
            print(sftp.listdir("/D:/Python"))

            content=sftp.read_text("/D:/Python/asdasdasd.py")
            print(content)

