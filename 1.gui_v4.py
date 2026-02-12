# -*- coding: utf-8 -*-
"""
https://www.pythontutorial.net/tkinter/tkinter-open-file-dialog/
Not_ready yet
@author: kec994
"""

from module_serial_g_code import *
from module_functions import *
from tkinter import *
import tkinter.font as font
from tkinter import filedialog as fd


global device, content_gcode, content, content_scaled

def show_cur_pos():
    global device
    x,y,z=device.get_mag_encoder()
    text=' X:'+str(x)+' Y:'+str(y)+' Z:'+str(z)
    lbl0.config(text=text)

def device_init():
    global device
    port=port_n.get()
    try:
        device=serial_g_code(port=port)
        lbl1.config(text="Port Con")
        show_cur_pos()
    except:
        lbl1.config(text="Port Not Con")

def device_disconnect():
    global device
    try:
        device.disconnect()
        lbl1.config(text="Port discon")
    except:
        lbl1.config(text="Port discon fail")
        
def absolute_move():
    global device
    try:
        device.set_absolute_pos()
        lbl2.config(text="Absolute Move")
    except:
        lbl2.config(text="Not Set")    

def relative_move():
    global device
    try:
        device.set_relative_pos()
        lbl2.config(text="Relative Move")
    except:
        lbl2.config(text="Not Set")   

def g_code(cmd):
    global device
    device.g_code(cmd)
    show_cur_pos()

def label_(lbl,text):
    lbl.config(text=text)
    
#%%
#%%
def select_gcode_file():
    global content_gcode
    filetypes = (('text file', '*.txt'), ('gcode file', '*.nc'), ('All file', '*.*'))

    task_file = fd.askopenfilename( title='Open G-Code file', #initialdir='/',
        filetypes=filetypes)

    #%%  Read From the File
    with open(task_file,"r") as f:
        content_gcode = f.readlines()
    task_file=task_file[-20:]
    label_(lbl_gcode_file,task_file)
    

def check_g_code_range(diff=0.5,optm=1):
    #G91 - Relative Positioning
    #G90 - Absolute Positioning
    
   # M2000;custom:line mode
   #M888 P0;custom:header is write&draw
    #M896 P2 F5000 H20  
    global device, content_gcode,content, content_scaled
    if optm==1:
        content,_=fun_optimize(content_gcode, diff=diff)  # Remove unnecessary movements
        _,x_min, x_max, y_min, y_max, command=fun_chk_min_max(content)
    elif optm==2:
        scale_gcode() # create content_scaled
        #content_scaled,_=fun_optimize(content_scaled, diff=diff)  # Remove unnecessary movements Not required
        _,x_min, x_max, y_min, y_max, command=fun_chk_min_max(content_scaled)

    #%%          
    #>>>>>>>>>>>>>>>>
    
    print('Checking Position')
    
    device.g_code('G00 Z25')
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
    print('checked')


def fun_execute_(device,content):
    n=len(content)
    complete=True
    print('Start Drawing.....')
    sleep(5)
    for i in range(n):
        if keyboard.is_pressed('q'):
            complete=False
            break
        
        temp='Step:'+str(i)+' of '+str(n)+', Code: '+content[i]
        label_(port_file_code,temp)
        print(temp)
        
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
    device.reset_workorigin()
    device.go_home()
    if complete==True:
        print('Task Completed')
    else:
        print('Manually Interrupted')
    
def execute_gcode():
    global device, content
    # Go to workspace center
    #device.g_code(temp)
    print('Moving to top of Workplace center')
    device.g_code('G0 X0 Y0 Z25')
    device.g_code('M400') # Wait for move to complete
    sleep(5)
    fun_execute_(device,content)
    #%%>>>>>>>>>>>>>>>>>>>>>>>>>
    
def scale_gcode():
    global device, content, content_scaled
    temp_x=float(port_x_scale.get())
    temp_y=float(port_y_scale.get())
    temp_z=float(port_z_scale.get())
    new_content,x_min, x_max, y_min, y_max, command, content_scaled= fun_scale_gcode(content,x_scale=temp_x, y_scale=temp_y, z_scale=temp_z)
    
def execute_scaled_gcode():
    global device, content_scaled
    # Go to workspace center
    #device.g_code(temp)
    print('Moving to top of Workplace center')
    device.g_code('G0 X0 Y0 Z25')
    device.g_code('M400') # Wait for move to complete
    sleep(5)
    fun_execute_(device,content_scaled)
    

if __name__ == '__main__':
    #%% tkinter initialize
    #%%
    padx=10
    pady=5
    root=Tk()
    root.title("Casper-MyCobot/Snake_Control_Work")
    #root.iconbitmap("icons\\utrgv.ico")
    h=1080
    w=1920
    root.geometry(str(w)+'x'+str(h))
    button_font = font.Font(family='Helvetica', size=10, weight='bold')
    
    
    
    
#%%    
    row=0
    port_n=Entry(root, width=5,bg='lemon chiffon', borderwidth=10)
    port_n.grid(row=row,column=0,columnspan=1, padx=padx,pady=pady)
    port_n.insert(0, 'COM4') #>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>
    port_n.config(font=("Courier", 20))
    
    Button(root,text="Connect", padx=padx, pady=pady, bg='goldenrod',font=button_font,command=(lambda:device_init())).grid(row=row,column=1)
    Button(root,text="Disconnect",padx=padx, pady=pady, bg='indian red',font=button_font,command=(lambda:device_disconnect())).grid(row=row,column=2)
    Button(root,text="Go Home",padx=padx, pady=pady, bg='green2',font=button_font,command=(lambda:device.go_home())).grid(row=row,column=3)
    
    Button(root,text="Set Workpiece Home",padx=padx, pady=pady, bg='wheat3',font=button_font,command=(lambda:[device.set_work_piece_frame_xyze(),label_(lbl3,'Ref_Workpiece')])).grid(row=row,column=4)
    Button(root,text="Go Workpiece Home",padx=padx, pady=pady, bg='navajo white',font=button_font,command=(lambda:g_code('G00 X0 Y0 Z0'))).grid(row=row,column=5)
    Button(root,text="Reset Workpiece Home",padx=padx, pady=pady, bg='lavender',font=button_font,command=(lambda:[device.reset_work_piece_frame(),label_(lbl3,'Ref_Machine')])).grid(row=row+1,column=5)
    
    Button(root,text="Show Current XYZ",padx=padx, pady=pady, bg='tan2',font=button_font,command=(lambda:show_cur_pos())).grid(row=row,column=6)

    lbl0=Label(root,text="X:NNNN Y:NNNN Z:NNNN",bg='white',fg='green', width=30)
    #lbl0=Label(root,text="X:2.000 X:2.000 X:2.000",bg='white',fg='green', width=30)
    lbl0.grid(row=row,column=7)
    lbl0.config(font=("Courier", 10))
    
    
    row+=1
    lbl1=Label(root,text="Port",bg='white',fg='green',width=15)
    lbl1.grid(row=row,column=0)
    lbl1.config(font=("Courier", 15))
    
    
    lbl3=Label(root,text="Ref_Machine",bg='white',fg='green',width=15)
    lbl3.grid(row=row,column=4)
    lbl3.config(font=("Courier", 15))
    
    row+=1
    Button(root,text="Exit",fg='red',font=button_font,width=15,command=root.destroy).grid(row=row,column=0)
    
    
    lbl2=Label(root,text="Absolute Move",bg='white',fg='green',width=15)
    lbl2.grid(row=row,column=3)
    lbl2.config(font=("Courier", 15))
    
    
    Button(root,text="Absolute Move", padx=padx, pady=pady, bg='goldenrod',font=button_font,command=(lambda:absolute_move())).grid(row=row,column=1)
    Button(root,text="Relative Move", padx=padx, pady=pady, bg='khaki4',font=button_font,command=(lambda:relative_move())).grid(row=row,column=2)
    
    bg1='deeppink2'
    bg2='chocolate1'
    Button(root,text="Disable XYZ", padx=padx, pady=pady, bg=bg1,font=button_font,command=(lambda:device.disable_stepper_all())).grid(row=row+1,column=1)
    Button(root,text="Enable XYZ", padx=padx, pady=pady, bg=bg2,font=button_font,command=(lambda:device.enable_stepper_all())).grid(row=row+1,column=2)
    Button(root,text="Disable X", padx=padx, pady=pady, bg=bg1,font=button_font,command=(lambda:device.disable_stepper_x())).grid(row=row+2,column=1)
    Button(root,text="Enable X", padx=padx, pady=pady, bg=bg2,font=button_font,command=(lambda:device.enable_stepper_x())).grid(row=row+2,column=2)
    Button(root,text="Disable Y", padx=padx, pady=pady, bg=bg1,font=button_font,command=(lambda:device.disable_stepper_y())).grid(row=row+3,column=1)
    Button(root,text="Enable Y", padx=padx, pady=pady, bg=bg2,font=button_font,command=(lambda:device.enable_stepper_y())).grid(row=row+3,column=2)
    Button(root,text="Disable Z", padx=padx, pady=pady, bg=bg1,font=button_font,command=(lambda:device.disable_stepper_z())).grid(row=row+4,column=1)
    Button(root,text="Enable Z", padx=padx, pady=pady, bg=bg2,font=button_font,command=(lambda:device.enable_stepper_z())).grid(row=row+4,column=2)
    
    row+=1
    col=3
    bg1='coral'
    bg2='orangered'
    Button(root,text="X 1", padx=padx, pady=pady, bg=bg1,font=button_font,command=(lambda:g_code('G00 X1'))).grid(row=row,column=col)
    Button(root,text="X -1", padx=padx, pady=pady, bg=bg2,font=button_font,command=(lambda:g_code('G00 X-1'))).grid(row=row+1,column=col)
    Button(root,text="X 5", padx=padx, pady=pady, bg=bg1,font=button_font,command=(lambda:g_code('G00 X5'))).grid(row=row+2,column=col)
    Button(root,text="X -5", padx=padx, pady=pady, bg=bg2,font=button_font,command=(lambda:g_code('G00 X-5'))).grid(row=row+3,column=col)
    Button(root,text="X 10", padx=padx, pady=pady, bg=bg1,font=button_font,command=(lambda:g_code('G00 X10'))).grid(row=row+4,column=col)
    Button(root,text="X -10", padx=padx, pady=pady, bg=bg2,font=button_font,command=(lambda:g_code('G00 X-10'))).grid(row=row+5,column=col)
    Button(root,text="X 50", padx=padx, pady=pady, bg=bg1,font=button_font,command=(lambda:g_code('G00 X50'))).grid(row=row+6,column=col)
    Button(root,text="X -50", padx=padx, pady=pady, bg=bg2,font=button_font,command=(lambda:g_code('G00 X-50'))).grid(row=row+7,column=col)
    
    col=4
    bg1='aquamarine1'
    bg2='cyan3'
    Button(root,text="Y 1", padx=padx, pady=pady, bg=bg1,font=button_font,command=(lambda:g_code('G00 Y1'))).grid(row=row,column=col)
    Button(root,text="Y -1", padx=padx, pady=pady, bg=bg2,font=button_font,command=(lambda:g_code('G00 Y-1'))).grid(row=row+1,column=col)
    Button(root,text="Y 5", padx=padx, pady=pady, bg=bg1,font=button_font,command=(lambda:g_code('G00 Y5'))).grid(row=row+2,column=col)
    Button(root,text="Y -5", padx=padx, pady=pady, bg=bg2,font=button_font,command=(lambda:g_code('G00 Y-5'))).grid(row=row+3,column=col)
    Button(root,text="Y 10", padx=padx, pady=pady, bg=bg1,font=button_font,command=(lambda:g_code('G00 Y10'))).grid(row=row+4,column=col)
    Button(root,text="Y -10", padx=padx, pady=pady, bg=bg2,font=button_font,command=(lambda:g_code('G00 Y-10'))).grid(row=row+5,column=col)
    Button(root,text="Y 50", padx=padx, pady=pady, bg=bg1,font=button_font,command=(lambda:g_code('G00 Y50'))).grid(row=row+6,column=col)
    Button(root,text="Y -50", padx=padx, pady=pady, bg=bg2,font=button_font,command=(lambda:g_code('G00 Y-50'))).grid(row=row+7,column=col)    

    
    col=5
    bg1='green2'
    bg2='darkolivegreen4'
    Button(root,text="Z 1", padx=padx, pady=pady, bg=bg1,font=button_font,command=(lambda:g_code('G00 Z1'))).grid(row=row,column=col)
    Button(root,text="Z -1", padx=padx, pady=pady, bg=bg2,font=button_font,command=(lambda:g_code('G00 Z-1'))).grid(row=row+1,column=col)
    Button(root,text="Z 5", padx=padx, pady=pady, bg=bg1,font=button_font,command=(lambda:g_code('G00 Z5'))).grid(row=row+2,column=col)
    Button(root,text="Z -5", padx=padx, pady=pady, bg=bg2,font=button_font,command=(lambda:g_code('G00 Z-5'))).grid(row=row+3,column=col)
    Button(root,text="Z 10", padx=padx, pady=pady, bg=bg1,font=button_font,command=(lambda:g_code('G00 Z10'))).grid(row=row+4,column=col)
    Button(root,text="Z -10", padx=padx, pady=pady, bg=bg2,font=button_font,command=(lambda:g_code('G00 Z-10'))).grid(row=row+5,column=col)
    Button(root,text="Z 50", padx=padx, pady=pady, bg=bg1,font=button_font,command=(lambda:g_code('G00 Z50'))).grid(row=row+6,column=col)
    Button(root,text="Z -50", padx=padx, pady=pady, bg=bg2,font=button_font,command=(lambda:g_code('G00 Z-50'))).grid(row=row+7,column=col)
    
    row+=6
    port_gcode=Entry(root, width=30,bg='lemon chiffon', borderwidth=5)
    port_gcode.grid(row=row,column=7,columnspan=50, padx=padx,pady=pady)
    port_gcode.insert(0, 'G00 X00.0 Y00.0 Z00.0') #>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>
    port_gcode.config(font=("Courier", 10))
    
    Button(root,text="Run G-Code", padx=padx, pady=pady, bg='lawngreen',font=button_font,command=(lambda:g_code(port_gcode.get()))).grid(row=row,column=6)
     
    
    #Open G-code
    row-=4
    Button(root,text="Select G-Code File", padx=padx, pady=pady, bg='aquamarine1',font=button_font,command=(lambda:select_gcode_file())).grid(row=row,column=6)
    lbl_gcode_file=Label(root,text="None",bg='white',fg='green',width=40)
    lbl_gcode_file.grid(row=row,column=7)
    lbl_gcode_file.config(font=("Courier", 10))
    
    
    row+=1
    Button(root,text="Examine G-Code Range", padx=padx, pady=pady, bg='cyan3',font=button_font,command=(lambda:check_g_code_range())).grid(row=row,column=6)
    Button(root,text="Examine Scaled G-Code Range", padx=padx, pady=pady, bg='cyan3',font=button_font,command=(lambda:check_g_code_range(optm=2))).grid(row=row+1,column=6)
    Button(root,text="Run G-Code File", padx=padx, pady=pady, bg='lawngreen',font=button_font,command=(lambda:execute_gcode())).grid(row=row,column=7)
    
    Button(root,text="Run Scaled G-Code", padx=padx, pady=pady, bg='lawngreen',font=button_font,command=(lambda:execute_scaled_gcode())).grid(row=row+2,column=7)
    Button(root,text="Scale G-Code File (x,y,z)", padx=padx, pady=pady, bg='lawngreen',font=button_font,command=(lambda:scale_gcode())).grid(row=row+2,column=0)
    
    port_x_scale=Entry(root, width=5,bg='lemon chiffon', borderwidth=5)
    port_x_scale.grid(row=row+3,column=0,columnspan=1, padx=padx,pady=pady)
    port_x_scale.insert(0, '1') #>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>
    port_x_scale.config(font=("Courier", 10))
    
    port_y_scale=Entry(root, width=5,bg='lemon chiffon', borderwidth=5)
    port_y_scale.grid(row=row+3,column=1,columnspan=1, padx=padx,pady=pady)
    port_y_scale.insert(0, '1') #>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>
    port_y_scale.config(font=("Courier", 10))
    
    port_z_scale=Entry(root, width=5,bg='lemon chiffon', borderwidth=5)
    port_z_scale.grid(row=row+3,column=2,columnspan=1, padx=padx,pady=pady)
    port_z_scale.insert(0, '1') #>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>
    port_z_scale.config(font=("Courier", 10))
    
    
    row+=1
    port_file_code=Entry(root, width=30,bg='lemon chiffon', borderwidth=5)
    port_file_code.grid(row=row,column=7,columnspan=50, padx=padx,pady=pady)
    port_file_code.insert(0, 'None') #>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>
    port_file_code.config(font=("Courier", 10))
    
    
    
    root.mainloop() 
    

    
    