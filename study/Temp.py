import winreg

CMD = r"C:\Windows\System32\cmd.exe"
FOD_HELPER = r'C:\Windows\System32\fodhelper.exe'
PYTHON_CMD = "python"
REG_PATH = r'Software\Classes\ms-settings\shell\open\command'
DELEGATE_EXEC_REG_KEY = r'DelegateExecute'


a = winreg.OpenKey(winreg.HKEY_CURRENT_USER, REG_PATH)
print(a)