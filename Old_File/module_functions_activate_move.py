# -*- coding: utf-8 -*-
"""
Created on Wed Mar 16 12:21:00 2022

@author: kec994
"""
import pandas as pd
import numpy as np
import keyboard
from time import sleep

from module_pydexarm import Dexarm

'''windows'''
#dexarm = Dexarm("COM67")
# Enable Stepper M17 X Y Z
# Disable Stepper M18 X Y Z


def execute_move_xyz(device, action, time_action, step_time=0.2):
    #M896 P2 F5000 H20
    n=len(time_action)
    for i in range(n):
        code='M896 '+'X'+str(action.iloc[i][0])+' Y'+str(action.iloc[i][1])+ 'Z'+str(action.iloc[i][2])
        delay=time_action.iloc[i][0]*step_time
        print('Step: {} of {}, delay: {}'.format(i,n,delay))
        device.g_code(code)
        device.g_code('M400') # Wait for move to complete
        sleep(delay)
    print('Task Completed')
    
#%%
#%%
#%%
#%%
#%%
if __name__ == "__main__":
    port='COM7'
    # Initialize
    device = Dexarm(port)
    n_joints=3
    
    device.g_code('M114') #Get Current Position
    device.go_home()
    
    input('Enter Any Key to Start executing........')
       
    #%%
    task_name='Task_01.xlsx'
    # Write File      

    # Read From Excel File
    with pd.ExcelFile(task_name) as reader:
        action = pd.read_excel(reader, sheet_name='joint_positions')
        time_action = pd.read_excel(reader, sheet_name='duration')
        step_time = pd.read_excel(reader, sheet_name='step_time')
    execute_move_xyz(device, action, time_action, step_time=step_time.iloc[0][0])
    
    device.disconnect()
    print('Device Disconnected')
    
    
    #execute_move_xyz(device, action, time_action, step_time=0.1)
