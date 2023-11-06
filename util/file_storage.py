import os

import paramiko
from django.conf import settings


class FileStorage:

    ssh = None
    sftp = None
    hostname = None
    password = None
    username = None
    port = 22

    def __init__(
        self,
        host=settings.FTP_FILE_HOST,
        username=settings.FTP_FILE_USERNAME,
        password=settings.FTP_FILE_PASSWORD,
    ):
        self.host = host
        self.username = username
        self.password = password

    def create_sftp_client(self, keyfilepath=None, keyfiletype=None):
        """
        create_sftp_client(host, port, username, password, keyfilepath, keyfiletype) -> SFTPClient

        Creates a SFTP client connected to the supplied host on the supplied port authenticating as the user with
        supplied username and supplied password or with the private key in a file with the supplied path.
        If a private key is used for authentication, the type of the keyfile needs to be specified as DSA or RSA.
        :rtype: SFTPClient object.
        """
        sftp = None
        key = None
        transport = None
        try:
            if keyfilepath is not None:
                # Get private key used to authenticate user.
                if keyfiletype == "DSA":
                    # The private key is a DSA type key.
                    key = paramiko.DSSKey.from_private_key_file(keyfilepath)
                else:
                    # The private key is a RSA type key.
                    key = paramiko.RSAKey.from_private_key(keyfilepath)

            # Create Transport object using supplied method of authentication.
            transport = paramiko.Transport((self.host, self.port))
            transport.connect(None, self.username, self.password, key)

            sftp = paramiko.SFTPClient.from_transport(transport)
            self.sftp = sftp
            return sftp
        except Exception as e:
            print(
                "An error occurred creating SFTP client: %s: %s"
                % (e.__class__, e)
            )
            if sftp is not None:
                sftp.close()
            if transport is not None:
                transport.close()
            pass

    def create_sftp_client2(self, keyfilepath=None, keyfiletype=None):
        """
        create_sftp_client(host, port, username, password, keyfilepath, keyfiletype) -> SFTPClient

        Creates a SFTP client connected to the supplied host on the supplied port authenticating as the user with
        supplied username and supplied password or with the private key in a file with the supplied path.
        If a private key is used for authentication, the type of the keyfile needs to be specified as DSA or RSA.
        :rtype: SFTPClient object.
        """
        ssh = None
        sftp = None
        key = None
        try:
            if keyfilepath is not None:
                # Get private key used to authenticate user.
                if keyfiletype == "DSA":
                    # The private key is a DSA type key.
                    key = paramiko.DSSKey.from_private_key_file(keyfilepath)
                else:
                    # The private key is a RSA type key.
                    key = paramiko.RSAKey.from_private_key(keyfilepath)

            # Connect SSH client accepting all host keys.
            ssh = paramiko.SSHClient()
            ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
            print(f"{self.host},{self.username},{self.password}")
            ssh.connect(
                self.host, self.port, self.username, self.password, key
            )

            # Using the SSH client, create a SFTP client.
            sftp = ssh.open_sftp()
            # Keep a reference to the SSH client in the SFTP client as to prevent the former from
            # being garbage collected and the connection from being closed.
            sftp.sshclient = ssh
            self.sftp = sftp
            return sftp
        except Exception as e:
            print(
                "An error occurred creating SFTP client: %s: %s"
                % (e.__class__, e)
            )
            if sftp is not None:
                sftp.close()
            if ssh is not None:
                ssh.close()
            pass

    def put_file(self, source, destination=None):
        if not destination:
            destination = os.path.basename(source)

        sftp = self.create_sftp_client2()
        if sftp:
            ssh = sftp.sshclient
            # folders = os.path.dirname(destination)

            # destination = settings.FTP_BASE_FOLDER + destination

            folders = os.path.dirname(destination)

            ssh.exec_command("mkdir -p " + folders)
            # source = source + settings.FTP_BASE_FOLDER

            print("sour", (source, destination))
            sftp.put(source, destination)
            sftp.close()
            ssh.close()
        return None

    def get_file(self, source, destination):
        sftp = self.create_sftp_client2()

        # source = settings.FTP_BASE_FOLDER.encode() + source
        if sftp:
            sftp.get(source, destination, prefetch=True)
        return None
