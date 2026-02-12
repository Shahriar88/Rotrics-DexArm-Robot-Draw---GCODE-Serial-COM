# -*- coding: utf-8 -*-
"""
Created on Tue Apr 12 22:30:30 2022

@author: kec994
"""

from module_serial_g_code import *


task_file="g_code\\superman.txt" # superman vaquero mascot Face4 IDREAM4D_2 utrgv_4d
with open(task_file,"r") as f:
    content = f.readlines()


content2,_,_,_,_,_=fun_chk_min_max(content)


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
        temp=pd.DataFrame(np.array([G_part,x1,y1]).reshape(1,-1))
        new_content=pd.concat([new_content,temp])            
    i+=1
    
    if i>=n:
        break
    

x_scale=1;
y_scale=1;
z_scale=1;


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
    
    

    if gp==0 and xp > -1 and yp > -1:
        x1 = float(temp[xp+1:yp])/x_scale
        y1 = float(temp[yp+1:npp])/y_scale
        G_part=temp[:xp]
        
        x1=round(x1,2)
        y1=round(y1,2)
        
        temp=pd.DataFrame(np.array([G_part,x1,y1]).reshape(1,-1))
        new_content=pd.concat([new_content,temp])                
        temp=G_part+' X'+str(x1)+ ' Y'+str(y1)
        
    elif gp==0 and zp>-1:
        G_part=temp[:zp]
        z1 = float(temp[zp+1:npp])/z_scale
        z1=round(z1,2)
        temp=G_part+' Z'+str(z1)
        
    else: # Other Command
        pass
    Scaled_g_code.append(temp)



    i+=1
    
    if i>=n:
        break


