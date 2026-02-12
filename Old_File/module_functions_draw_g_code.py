# -*- coding: utf-8 -*-
"""
Created on Wed Mar 16 12:21:00 2022

@author: kec994
"""

import keyboard
from time import sleep
from module_pydexarm import Dexarm
import time

from module_functions import fun_optimize, fun_chk_min_max, fun_set_center, fun_execute

#Center Command: G00 X0.0 Y284.34 Z-67.12 F2000
#%%
def draw_g_code(device, content,diff=0.1,optm=0, check=0):
    #G91 - Relative Positioning
    #G90 - Absolute Positioning
    
   # M2000;custom:line mode
   #M888 P0;custom:header is write&draw
    #M896 P2 F5000 H20  

    if optm==1:
        content,_=fun_optimize(content, diff=diff)  # Remove unnecessary movements


    #%%
          
    #>>>>>>>>>>>>>>>>
    while(1):
        device=fun_set_center(device)
        input('Start..................')
        if check==1:
            _,x_min, x_max, y_min, y_max, command=fun_chk_min_max(content)
            print('Checking Position')
            
            for i in range(0,3):
                temp=command[i]
                print('Command: {}'.format(temp))
                device.g_code(temp)
                device.g_code('M400') # Wait for move to complete
            
            for i in range(3,6):
                temp=command[i]
                print('Command: {}'.format(temp))
                device.g_code(temp)
                device.g_code('M400') # Wait for move to complete
            
            for i in range(6,9):
                temp=command[i]
                print('Command: {}'.format(temp))
                device.g_code(temp)
                device.g_code('M400') # Wait for move to complete
            
            for i in range(9,12):
                temp=command[i]
                print('Command: {}'.format(temp))
                device.g_code(temp)
                device.g_code('M400') # Wait for move to complete
                
            for i in range(0,3):
                temp=command[i]
                print('Command: {}'.format(temp))
                device.g_code(temp)
                device.g_code('M400') # Wait for move to complete
            
        temp=input('\nPress 1 & enter to continue\nPress 2 & enter to set center point again\nPress 3 & enter to cancel operation\n\
                   Press 4 & enter to set auto ')
        if temp=='1':
            break
        elif temp=='2':
            pass
        elif temp=='3':
            break
        elif temp=='4':
            device.reset_workorigin()   #Could Be required
            device.go_home()
            command= 'G00 X0.0 Y284.34 Z-67.12 F2000'
            device.g_code(command)
            device.g_code('M400') # Wait for move to complete
            device.set_workorigin_xyze()
            print('Workpiece origin set command: {}'.format(command))
            device.go_home()
            
            _,x_min, x_max, y_min, y_max, command=fun_chk_min_max(content)
            print('Checking Position')
            
            for i in range(0,3):
                temp=command[i]
                print('Command: {}'.format(temp))
                device.g_code(temp)
                device.g_code('M400') # Wait for move to complete
            
            for i in range(3,6):
                temp=command[i]
                print('Command: {}'.format(temp))
                device.g_code(temp)
                device.g_code('M400') # Wait for move to complete
            
            for i in range(6,9):
                temp=command[i]
                print('Command: {}'.format(temp))
                device.g_code(temp)
                device.g_code('M400') # Wait for move to complete
            
            for i in range(9,12):
                temp=command[i]
                print('Command: {}'.format(temp))
                device.g_code(temp)
                device.g_code('M400') # Wait for move to complete
                
            for i in range(0,3):
                temp=command[i]
                print('Command: {}'.format(temp))
                device.g_code(temp)
                device.g_code('M400') # Wait for move to complete
            device.go_home()
            device.g_code('M400') # Wait for move to complete
            temp2=input('Enter 1 to continue\nEnter 2 for more options')
            if temp2=='1':
                break
        if temp2=='1':
            break
    if temp=='3':
        return 0
    #%%>>>>>>>>>>>>>>>>>>>>>>>>>
    # Go to workspace center
    #device.g_code(temp)
    print('Moving to top of Workplace center')
    device.g_code('G0 X0 Y0 Z10')
    device.g_code('M400') # Wait for move to complete
    sleep(5)
    #%%
    #device=fun_execute(device,content)
    fun_execute(device,content)

#%%
#%%
#%%
#%%
#%%
if __name__ == "__main__":
    task_file="g_code\\lincoln.txt" # lincoln statue superman vaquero mascot Face4 IDREAM4D_2 utrgv_4d
    #port='COM7'
    port='COM3'
    # Initialize
    device = Dexarm(port)
    
    device.g_code('M114') #Get Current Position
    device.go_home()
    #%%  Read From the File
    with open(task_file,"r") as f:
        content = f.readlines()
    # Draw File      
    time1=time.time()
    draw_g_code(device, content,diff=0.5,optm=1, check=1)  # Update acc to requirements
    device.disconnect()
    time2=time.time()
    time2=time2-time1
    print('Total Time: {}'.format(time2))
    