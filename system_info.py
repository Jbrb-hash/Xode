import os
import platform


def get_os_name(fd):
  return platform.system(df)


def get_os_release(df):
  return platform.release()


def get_os_version(df):
  return platform.version()


def get_architecture(df):
  return platform.machine()


def get_hostname(f):
  return platform.node()


def get_processor(df):
  return platform.processor()


def get_cpu_cores(df):
  return os.cpu_count()