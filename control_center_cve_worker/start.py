"""Provision shared evidence and launch the worker as the Control Center service user."""
import ctypes
import os
import stat
import sys
import tempfile

UID = 10001
EVIDENCE = "control-center-evidence"
DIRECTORY_FLAGS = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW


def main():
    socket = os.stat("/var/run/docker.sock")
    if not stat.S_ISSOCK(socket.st_mode):
        raise SystemExit("Docker API socket unavailable. Disable Protection mode for the CVE worker only.")

    libc = ctypes.CDLL(None, use_errno=True)
    if libc.prctl(38, 1, 0, 0, 0):
        raise OSError(ctypes.get_errno(), "Cannot set no-new-privileges")

    share = os.open("/share", DIRECTORY_FLAGS)
    try:
        try:
            os.mkdir(EVIDENCE, 0o750, dir_fd=share)
        except FileExistsError:
            pass
        metadata = os.stat(EVIDENCE, dir_fd=share, follow_symlinks=False)
        if not stat.S_ISDIR(metadata.st_mode) or metadata.st_mode & 0o022:
            raise PermissionError("Untrusted shared evidence directory")
        if metadata.st_uid == 0:
            directory = os.open(EVIDENCE, DIRECTORY_FLAGS, dir_fd=share)
            try:
                current = os.fstat(directory)
                if (current.st_dev, current.st_ino) != (metadata.st_dev, metadata.st_ino):
                    raise PermissionError("Shared evidence directory changed")
                os.fchmod(directory, 0o750)
                os.fchown(directory, UID, UID)
            finally:
                os.close(directory)
        elif metadata.st_uid != UID:
            raise PermissionError("Unexpected shared evidence directory owner")
    finally:
        os.close(share)

    os.setgroups([socket.st_gid])
    os.setgid(UID)
    os.setuid(UID)
    os.umask(0o027)
    os.environ["PATH"] = "/usr/local/bin:/usr/bin:/bin"
    os.environ["HOME"] = tempfile.mkdtemp(prefix="control-center-worker-")
    if not os.access("/var/run/docker.sock", os.R_OK | os.W_OK):
        raise PermissionError("CVE worker cannot access the Docker API socket")
    if not os.access(f"/share/{EVIDENCE}", os.W_OK | os.X_OK):
        raise PermissionError("CVE worker cannot write the shared evidence directory")
    os.execv(sys.executable, [sys.executable, "-m", "control_center.cve_worker", "--control",
                              "--output", f"/share/{EVIDENCE}/cve.json"])


if __name__ == "__main__":
    try:
        main()
    except FileNotFoundError as error:
        if error.filename == "/var/run/docker.sock":
            raise SystemExit("Docker API socket unavailable. Disable Protection mode for the CVE worker only.") from None
        raise
