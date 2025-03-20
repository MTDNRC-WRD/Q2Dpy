import config
import os
import win32com.client


hec = win32com.client.Dispatch(f"RAS{config.hec_version}.HECRASController")
hec.QuitRas()
hec.ShowRas()  # show HEC-RAS window
# full filename of the RAS project
RASProject = os.path.join(os.getcwd(), config.prj_filename)
hec.Project_Open(RASProject)
# to be populated: number and list of messages, blocking mode
NMsg, TabMsg, block = None, None, True