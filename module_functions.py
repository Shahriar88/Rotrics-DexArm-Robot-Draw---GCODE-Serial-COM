# -*- coding: utf-8 -*-
"""
Created on Sun Apr  3 01:41:27 2022

@author: kec994
"""

import pandas as pd
import numpy as np
import keyboard
from time import sleep
from math import trunc # for float to int of Z axis

#%%
#%% set center
def fun_set_center(device):
    #%% Set Origin/Center of work piece
    #>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>
    
    device.reset_work_piece_frame()   #Could Be required
    device.go_home()
    device.disable_stepper_yz()
    input('Take the tip of the pen to the center of workpiece and press any key and enter  >>')
    device.enable_stepper_yz()
    #>>>>>>>>>>>>>>>>>>>>>>>>>>
    x,y,z=device.get_mag_encoder()
    print('Rot X {}, y= {}, z={}'.format(x,y,z))
    x,y,z,e,a,b,c=device.get_current_position()
    
    
    temp='G00'+' X' +str(x) +' Y' +str(y)+' Z' +str(z) +' F2000' #Absolute move to page origin
    device.set_workorigin_xyze() # Workplace is new orizin
    
    print('Center Command: {}'.format(temp))
    device.g_code('G90') # Absolute Positioning according to workplace
    device.go_home()
    device.g_code('M400') # Wait for move to complete
    return device

#%%
def fun_optimize(content,diff=0.1):
    n=len(content)
    new_content=[]
    new_content.append(content[0])
    tracker=[]
    
    i=0
    j=1
    tracker.append(i)
    while (1):

        temp=new_content[i]
        temp2=content[j]
        
        xp=temp.find("X")
        yp=temp.find("Y")
        npp=temp.find("\n")
        if xp > -1 and yp > -1:
            x1 = float(temp[xp+1:yp])
            y1 = float(temp[yp+1:npp])
            calc=1
        else:
            calc=0
            
            
        xp=temp2.find("X")
        yp=temp2.find("Y")
        npp=temp2.find("\n")
        if temp2.find("X") > -1 and temp2.find("Y") and calc!=0> -1:
            x2 = float(temp2[xp+1:yp])
            y2 = float(temp2[yp+1:npp])
        else:
            calc=0
            new_content.append(content[j])
            i+=1
            tracker.append(j)


        if calc==1 and (abs(x1-x2)>=diff or abs(y1-y2)>=diff):
            new_content.append(content[j])
            i+=1
            tracker.append(j)
        j+=1
        if j>=n:
            break
    return new_content,tracker
#%%
#%%
#%%
def fun_chk_min_max(content):
    
    n=len(content)
    new_content=np.array([0,0]).reshape(1,-1)
    new_content=pd.DataFrame(new_content)
    i=0
    while (1):

        temp=content[i]
        
        xp=temp.find("X")
        yp=temp.find("Y")
        npp=temp.find("\n")
        if xp > -1 and yp > -1:
            x1 = float(temp[xp+1:yp])
            y1 = float(temp[yp+1:npp])
            G_part=temp[:xp]
            #temp=pd.DataFrame(np.array([G_part,x1,y1]).reshape(1,-1))
            temp=pd.DataFrame(np.array([x1,y1]).reshape(1,-1))
            
            new_content=pd.concat([new_content,temp])            
        i+=1
        
        if i>=n:
            break
        
    x_min=min(new_content.iloc[:,0])
    x_max=max(new_content.iloc[:,0])
    y_min=min(new_content.iloc[:,1])
    y_max=max(new_content.iloc[:,1])
    
    
    comz_1='G00 Z0'
    comz_2='G00 Z30'
    
    com1='G00'+' X' +str(x_min) +' Y' +str(y_min) # go to min min
    com2='G00'+' X' +str(x_min) +' Y' +str(y_max) # go to min min
    com3='G00'+' X' +str(x_max) +' Y' +str(y_max) # go to min min
    com4='G00'+' X' +str(x_max) +' Y' +str(y_min) # go to min min
    
    command=[com1,comz_1,comz_2,  com2,comz_1,comz_2,  com3,comz_1,comz_2,  com4,comz_1,comz_2]
    
    
    print(x_min, x_max, y_min, y_max)
    return new_content,x_min, x_max, y_min, y_max, command
#%%
def fun_scale_gcode(content,x_scale=1, y_scale=1, z_scale=1):
    n=len(content)
    new_content=np.array([0,0]).reshape(1,-1)
    new_content=pd.DataFrame(new_content)
    Scaled_g_code=[]
    i=0
    
    while (1):
    
        temp=content[i]
        
        xp=temp.find("X")
        yp=temp.find("Y")
        zp=temp.find("Z")
        gp=temp.find("G")
        npp=temp.find("\n")
        
        
    #>>>>>>>>>>>>>>>>>>>>
        if gp==0 and xp > -1 and yp > -1:
            x1 = float(temp[xp+1:yp])*x_scale
            y1 = float(temp[yp+1:npp])*y_scale
            G_part=temp[:xp]
            
            x1=round(x1,2) # rouning 2 decimal
            y1=round(y1,2) # rouning 2 decimal
            
            #temp=pd.DataFrame(np.array([G_part,x1,y1]).reshape(1,-1))
            temp=pd.DataFrame(np.array([x1,y1]).reshape(1,-1))
            new_content=pd.concat([new_content,temp])                
            temp=G_part+' X'+str(x1)+ ' Y'+str(y1)
            
        elif gp==0 and zp>-1:
            G_part=temp[:zp]
            z1 = float(temp[zp+1:npp])*z_scale
            z1=trunc(z1) # Only Integer
            temp=G_part+' Z'+str(z1)
            
        else: # Other Command
            pass
        Scaled_g_code.append(temp)
    
    
    
        i+=1
        if i>=n:
            break
        
    #>>>>>>>>>>>>>>
    x_min=min(new_content.iloc[:,0])
    x_max=max(new_content.iloc[:,0])
    y_min=min(new_content.iloc[:,1])
    y_max=max(new_content.iloc[:,1])
    
    
    comz_1='G00 Z0'
    comz_2='G00 Z30'
    
    com1='G00'+' X' +str(x_min) +' Y' +str(y_min) # go to min min
    com2='G00'+' X' +str(x_min) +' Y' +str(y_max) # go to min min
    com3='G00'+' X' +str(x_max) +' Y' +str(y_max) # go to min min
    com4='G00'+' X' +str(x_max) +' Y' +str(y_min) # go to min min
    
    command=[com1,comz_1,comz_2,  com2,comz_1,comz_2,  com3,comz_1,comz_2,  com4,comz_1,comz_2]
    print(x_min, x_max, y_min, y_max)
    return new_content,x_min, x_max, y_min, y_max, command, Scaled_g_code
    

#%%
#%%
#%%
def fun_execute(device,content):
    n=len(content)
    complete=True
    print('Start Drawing.....')
    sleep(5)
    for i in range(n):
        if keyboard.is_pressed('q'):
            complete=False
            break
        print('Step: {} of {}, Code: {}'.format(i,n,content[i]))
        
        if content[i][0]==';' or content[i][0]=='\n':  
            pass
        else:
            device.g_code(content[i])
            device.g_code('M400') # Wait for move to complete
            string = device.serial_.readline().decode("utf-8")
            print('Read:',string)
            
        # Check and delete    
        #if content[i]=='G1 Z-15\n' or content[i]=='G1 Z15\n':
         #   sleep(1)
    device.reset_work_piece_frame()
    device.go_home()
    if complete==True:
        print('Task Completed')
    else:
        print('Manually Interrupted')
    
   # return device
    

#%%
#%%


if __name__ == "__main__":
    task_file="g_code\\superman.txt" # superman vaquero mascot Face4 IDREAM4D_2 utrgv_4d
    with open(task_file,"r") as f:
        content = f.readlines()
        
    new,tracker=fun_optimize(content,diff=0.5) # diff increases accuracy decreases
    
    new_content,x_min, x_max, y_min, y_max, command=fun_chk_min_max(new)

