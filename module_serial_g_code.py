# https://gcodetutor.com/fanuc-training-course/g28-gcode.html
# https://marlinfw.org/meta/gcode/
# https://en.wikipedia.org/wiki/G-code

import serial # pip install pyserial==3.5
import re

class serial_g_code:

    def __init__(self, port,baud=115200):
        self.serial_ = serial.Serial(port, baud, timeout=None)
        self.open_stat = self.serial_.isOpen()
        self.port=port
        if self.open_stat:
            self.con_status=port+'_port_open_success'
            print('serial_g_code: {} open'.format(self.serial_.name))
        else:
            self.con_status=port+'_port_open_fail'
            print('Failed to open serial port')

    def send_serial_cmd(self, data):
        self.serial_.write(data.encode())
        while True:
            str = self.serial_.readline().decode("utf-8")
            if len(str) > 0:
                if str.find("ok") > -1:
                    print("read success")
                    break
                else:
                    print("read：", str)
                    
    def _print_cmd(self,data):
        self.serial_.write(data.encode())
        while True:
            str = self.serial_.readline().decode("utf-8")
            if len(str) > 0:
                if str.find("ok") > -1:
                    print("read success:",str)
                    break
                else:
                    print("read：", str)
        
    #>>>>>>>>>>>>>>>>>>>>>>>>>><<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<                    
    def go_home(self):
        self.send_serial_cmd("M1112\r")

    def go_home_G(self):
        '''Home all axes'''
        self.send_serial_cmd("G28\r")
        
    def go_home_G_x(self):
        self.send_serial_cmd("G28 X\r")
        
    def go_home_G_y(self):
        self.send_serial_cmd("G28 Y\r")
        
    def go_home_G_z(self):
        self.send_serial_cmd("G28 Z\r")

    #>>>>>>>>>>>>>>>>>>>>>>>>>><<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<  
    def set_feed_g0(self, feed=2000):
        '''Usually without extrusion'''
        cmd='G0 F'+str(feed)+" \r"
        self.send_serial_cmd(cmd)
        
    def set_feed_g1(self, feed=2000):
        '''Usually with extrusion'''
        cmd='G1 F'+str(feed)+" \r"
        self.send_serial_cmd(cmd)
    #>>>>>>>>>>>>>>>>>>>>>>>>>><<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<  

    #>>>>>>>>>>>>>>>>> Important for drawing
    def set_absolute_pos(self):
        self.send_serial_cmd("G90\r")
    
    def set_relative_pos(self):
        self.send_serial_cmd("G91\r")
        
    def set_cur_pos_as(self,x=0,y=0,z=0):
        '''X, Y, Z and Extruder'''
        cmd='G92 X'+str(x)+ ' Y'+str(y)+ ' Z'+str(z)+'\r'
        self.send_serial_cmd(cmd)
    
    def set_work_piece_frame_xyze(self): 
        '''X, Y, Z and Extruder'''
        self.send_serial_cmd("G92 X0 Y0 Z0 E0\r")
    
    def set_work_piece_frame_x(self):
        self.send_serial_cmd("G92 X0\r")
        
    def set_work_piece_frame_y(self):
        self.send_serial_cmd("G92 Y0\r")
        
    def set_work_piece_frame_z(self):
        self.send_serial_cmd("G92 Z0\r")
        
    def set_work_piece_frame_e(self):
        self.send_serial_cmd("G92 E0\r")
        
    def set_shutdown_time_no_act(self,t=600):
        cmd='M85 S'+str(t)+'\r'
        
    def reset_work_piece_frame(self):
        self.send_serial_cmd("G92.1\r")
        
    def print_firmware_info(self):
        self._print_cmd("M115\r")

    def print_endstop_info(self):
        '''M119 - Endstop States'''
        self._print_cmd("M119\r")        
        
    #>>>>>>>>>>>>>>>>>>>>    

    def set_acc_(self, acc_, trvl_acc_, retract_acc_=60):
        cmd = "M204"+"P" + str(acc_) + "T"+str(trvl_acc_) + "T" + str(retract_acc_) + "\r"
        self.send_serial_cmd(cmd)
    
    #>>>>>>>>>>>>>>>>>>>>>>>>>><<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>
    def get_device_type(self):
        self.serial_.write('M888\r'.encode())
        while True:
            str = self.serial_.readline().decode("utf-8")
            if len(str) > 0:
                if str.find("PEN") > -1:
                    device_type = 'PEN'
                if str.find("LASER") > -1:
                    device_type = 'LASER'
                if str.find("PUMP") > -1:
                    device_type = 'PUMP'
                if str.find("3D") > -1:
                    device_type = '3D'
            if len(str) > 0:
                if str.find("ok") > -1:
                    return device_type
    #>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>
    def set_device_type(self, kind):
        '''   0: Pen 1: Laser 2: Pump 3: 3D  '''
        self.send_serial_cmd("M888 P" + str(kind) + "\r")
        
    def set_device_type_as_pen(self):
        self.send_serial_cmd("M888 P0\r")
    def set_device_type_as_laser(self):
        self.send_serial_cmd("M888 P1\r")
    def set_device_type_as_pump(self):
        self.send_serial_cmd("M888 P2\r")
    def set_device_type_as_3D(self):
        self.send_serial_cmd("M888 P3\r")
    #>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>
    #>>>>>>>>>>>>>>>>>>>>>>>>>><<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>
    def get_servo_pos(self,index=0):
        cmd='M280 P'+str(index)
        self._print_cmd(cmd)
        
    def set_servo_pos(self,index=0,pos=0):
        cmd='M280 P'+str(index)+'  S'+str(pos)
        self._print_cmd(cmd)

    #>>>>>>>>>>>>>>>>>>>>>>>>>>>>
    def get_servo_angle(self,index=0):
        cmd='M281 P'+str(index)
        self._print_cmd(cmd)
        
    def set_servo_angle(self,index=0,angle=90,stow=0):
        ''' M281 P0 L90 U0
        Set 90° deploy and 0° stow angles for servo 0
        '''
        cmd='M281 P'+str(index)+'  L'+str(angle)+'  U'+str(stow)
        self._print_cmd(cmd)        
    
    #>>>>>>>>>>>>>>>>>>>>>>>>>><<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>
    def move_to(self, x, y, z, feedrate=2000):
        cmd = "G1"+" F" + str(feedrate) + " X"+str(x) + " Y" + str(y) + " Z" + str(z) + "\r"
        self.send_serial_cmd(cmd)

    def fast_move_to(self, x, y, z, feedrate=2000):
        cmd = "G0"+" F" + str(feedrate) + " X"+str(x) + " Y" + str(y) + " Z" + str(z) + "\r"
        self.send_serial_cmd(cmd)

    def get_current_position(self):
        self.serial_.write('M114\r'.encode())
        while True:
            str = self.serial_.readline().decode("utf-8")
            if len(str) > 0:
                if str.find("X:") > -1:
                    temp = re.findall(r"[-+]?\d*\.\d+|\d+", str)
                    x = float(temp[0])
                    y = float(temp[1])
                    z = float(temp[2])
                    e = float(temp[3])
            if len(str) > 0:
                if str.find("DEXARM Theta") > -1:
                    temp = re.findall(r"[-+]?\d*\.\d+|\d+", str)
                    a = float(temp[0])
                    b = float(temp[1])
                    c = float(temp[2])
            if len(str) > 0:
                if str.find("ok") > -1:
                    return x,y,z,e,a,b,c
    #>>>>>>>>>>>>>>>>>>>>>><<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<
    def move_absolute_x(self,x=0):
        '''Move absolute/machine co-ordinate'''
        cmd = "G53 X"+str(x) +" \r"
        self.send_serial_cmd(cmd)
    def move_absolute_y(self,y=0):
        cmd = "G53 Y"+str(y) +" \r"
        self.send_serial_cmd(cmd)
    def move_absolute_z(self,z=0):
        cmd = "G53 Z"+str(z) +" \r"
        self.send_serial_cmd(cmd)    
    #>>>>>>>>>>>>>>>>>>>>>><<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<
    def save_cur_pos(self,mem_slot=0):
        '''Save the current position of all axes in an SRAM buffer for later recall with G61'''
        cmd='G60 S'+str(mem_slot)+'\r'
        self.send_serial_cmd(cmd)
        
    def return_mem_slot_pos(self,mem_slot=0):
        cmd='G61 S'+str(mem_slot)+' XYZ'+'\r'
        self.send_serial_cmd(cmd)
        
    def return_mem_slot_pos_xy(self,mem_slot=0):
        cmd='G61 S'+str(mem_slot)+' XY'+'\r'
        self.send_serial_cmd(cmd)
    #>>>>>>>>>>>>>>>>>>>>>><<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<
    def delay_ms(self, val):
        self.send_serial_cmd("G4 P" + str(val) + '\r')

    def delay_s(self, val):
        self.send_serial_cmd("G4 S" + str(val) + '\r')

    """SoftGripper & AirPicker"""
    def soft_gripper_pick(self):
        self.send_serial_cmd("M1001\r")

    def soft_gripper_place(self):
        self.send_serial_cmd("M1000\r")

    def soft_gripper_nature(self):
        self.send_serial_cmd("M1002\r")

    def soft_gripper_stop(self):
        self.send_serial_cmd("M1003\r")

    def air_picker_pick(self):
        self.send_serial_cmd("M1000\r")

    def air_picker_place(self):
        self.send_serial_cmd("M1001\r")

    def air_picker_nature(self):
        self.send_serial_cmd("M1002\r")

    def air_picker_stop(self):
        self.send_serial_cmd("M1003\r")

    """Laser"""
    def laser_on(self, value=0):
        self.send_serial_cmd("M3 S" + str(value) + '\r')

    def laser_off(self):
        self.send_serial_cmd("M5\r")

    """Conveyor Belt"""
    def conveyor_belt_forward(self, speed=0):
        self.send_serial_cmd("M2012 S" + str(speed) + 'D0\r')
    def conveyor_belt_backward(self, speed=0):
        self.send_serial_cmd("M2012 S" + str(speed) + 'D1\r')
    def conveyor_belt_stop(self, speed=0):
        self.send_serial_cmd("M2013\r")
    
    """Direct G-code"""
    def g_code(self,code):
        self.send_serial_cmd(code+'\r')
    

    #>>>>>>>>>>>>>>>>>>>>>>>>>><<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<
    def find_workpiece_z(self):
        '''Move the probe until it hits something in the Z axis.'''
        self.send_serial_cmd("G30\r")
        
    def find_workpiece_z_at_x(self, x=0):
        '''Move the probe until it hits something in the Z axis at x.'''
        cmd='G30 X'+str(x)+' \r'
        self.send_serial_cmd(cmd)       
        
    def find_workpiece_z_at_y(self, y=0):
        '''Move the probe until it hits something in the Z axis at y.'''
        cmd='G30 Y'+str(y)+' \r'
        self.send_serial_cmd(cmd)    
        
    def find_workpiece_z_at_x_y(self, x=0, y=0):
        '''Move the probe until it hits something in the Z axis at x,y.'''
        cmd='G30 X'+str(x)+'   Y'+str(y)  +' \r'
        self.send_serial_cmd(cmd)    
        
    
    def find_workpiece_z_trigger(self):
        '''G31 - Dock Sled'''
        self.send_serial_cmd("G31\r")
        

    #>>>>>>>>>>>>>>>>>>>>>>>>>><<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<
    
    def set_xyz_as_center(self,x=0,y=0,z=0):
        cmd='G52 X'+str(x)+'   Y'+str(y)  +'   Z'+str(z)  +' \r'
        self.send_serial_cmd(cmd)
    
    
        

    """Enable/Disable Stepper"""
    # Enable Stepper M17 X Y Z
    # Disable Stepper M18 X Y Z
    
    #>>>>>>>>>>>>>>>>>>>>>>>>>>
    def enable_stepper_all(self):
        self.send_serial_cmd('M17  X Y Z'+'\r')
    def disable_stepper_all(self):
        self.send_serial_cmd('M18  X Y Z'+'\r')
        
    #>>>>>>>>>>>>>>>>>>>>>>>>>>    
    def enable_stepper_xy(self):
        self.send_serial_cmd('M17 X Y'+'\r')
    def disable_stepper_xy(self):
        self.send_serial_cmd('M18 X Y'+'\r')

        
        
    #>>>>>>>>>>>>>>>>>>>>>>>>>>
    def enable_stepper_yz(self):
        self.send_serial_cmd('M17 Y Z'+'\r')
    def disable_stepper_yz(self):
        self.send_serial_cmd('M18 Y Z'+'\r')
        

    #>>>>>>>>>>>>>>>>>>>>>>>>>>
    def enable_stepper_zx(self):
        self.send_serial_cmd('M17 X Z'+'\r')
    def disable_stepper_zx(self):
        self.send_serial_cmd('M18 X Z'+'\r')
        
    #>>>>>>>>>>>>>>>>>>>>>>>>>>
    def enable_stepper_x(self):
        self.send_serial_cmd('M17 X'+'\r')
    def disable_stepper_x(self):
        self.send_serial_cmd('M18 X'+'\r')

    #>>>>>>>>>>>>>>>>>>>>>>>>>>
    def enable_stepper_y(self):
        self.send_serial_cmd('M17 Y'+'\r')
    def disable_stepper_y(self):
        self.send_serial_cmd('M18 Y'+'\r')
        
        
    #>>>>>>>>>>>>>>>>>>>>>>>>>>
    def enable_stepper_z(self):
        self.send_serial_cmd('M17 Z'+'\r')
    def disable_stepper_z(self):
        self.send_serial_cmd('M18 Z'+'\r')
        
    #>>>>>>>>>>>>>>>>>>>>>>>>>><<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<    
    
    def set_unit_inch(self):
        self.send_serial_cmd('M20'+'\r')
        
    def set_unit_mm(self):
        self.send_serial_cmd('M21'+'\r')
    #>>>>>>>>>>>>>>>>>>>>>>>>>><<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<    
    def set_work_plane_xy(self):
        self.send_serial_cmd('G17'+'\r')
    def set_work_plane_zx(self):
        self.send_serial_cmd('G18'+'\r')
    def set_work_plane_yz(self):
        self.send_serial_cmd('G19'+'\r')
    #>>>>>>>>>>>>>>>>>>>>>>>>>><<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<    
    # Park the nozzle at a predefined XYZ position.
    def park_nozzle_p0_r(self):
        '''If current Z-pos is lower than Z-park then the nozzle will be raised to reach Z-park height'''
        self.send_serial_cmd('G27 P0'+'\r')
        
    def park_nozzle_p1_rl(self):
        '''No matter the current Z-pos, the nozzle will be raised/lowered to reach Z-park height'''
        self.send_serial_cmd('G27 P1'+'\r')   
        
    def park_nozzle_p2_r(self):
        ''' The nozzle height will be raised by Z-park amount but never going over the machine’s limit of Z_MAX_POS'''
        self.send_serial_cmd('G27 P2'+'\r')        
    #>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>
    def disconnect(self):
        self.serial_.close()
        self.con_status=self.port+'_port_disconnect'
        
        
    def quick_stop(self): 
        '''Stop all steppers instantly'''
        self.send_serial_cmd('M410'+'\r')
        
    def emergency_stop(self): 
        '''A reset is required to return to operational mode'''
        self.send_serial_cmd('M112'+'\r')
        
    #>>>
    def get_slope_xy(self):
        self.send_serial_cmd('M892'+'\r')
        
        
    
    #>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>><<<<<<<<<<<<<<<<<<<<<<<<< 
    def get_mag_encoder(self):
        '''magnetic encoder value'''
        self.serial_.write('M895\r'.encode())
        while True:
            str = self.serial_.readline().decode("utf-8")
            if len(str) > 0:
                if str.find("X:") > -1:
                    temp = re.findall(r"[-+]?\d*\.\d+|\d+", str)
                    x = float(temp[0])
                    y = float(temp[1])
                    z = float(temp[2])
                   
                if len(str) > 0:
                    if str.find("ok") > -1:
                        return x,y,z
    #>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>><<<<<<<<<<<<<<<<<<<<<<<<<
            
        
if __name__ == "__main__":
    device=serial_g_code('COM7')
    device.go_home()        
    
    func_list=[attribute for attribute in dir(device) if callable(getattr(device, attribute))] # and attribute.startswith('__') is False]
    
    temp1=set(dir(device))
    temp2=set(func_list)
    variables=temp1.difference(temp2)
    
    device.__dict__
    device.__module__
    device.__weakref__    
    device.open_stat
    device.__doc__
    device.con_status
    device.serial_
    
    device.g_code('G00 Z10')
    
    device.reset_work_piece_frame()
    
    
    device.print_firmware_info()
    device.print_endstop_info()
    
    device.get_servo_angle(1)
    
    device.move_to(20, 10,10)  #""""""""""""""""
    device.set_relative_pos()
    device.set_absolute_pos()
    
    
    device.disable_stepper_x()
    device.disable_stepper_y()
    device.disable_stepper_z()

    device.enable_stepper_all()

    device.go_home()
    device.go_home_G()
    device.park_nozzle_p0_r() # echo:Home XYZ First
    device.park_nozzle_p1_rl() # echo:Home XYZ First
    device.park_nozzle_p2_r() # echo:Home XYZ First
    
    device.get_slope_xy() #many Info
    
    device.set_unit_mm() #Unknown command: "M21"
    device.get_current_position()
    device.get_device_type()    
    device.get_mag_encoder()
    
    
    
    device.get_servo_pos(1) # infinite wait
    device.get_current_position()
    
    device.find_workpiece_z() #Unknown command: "G30"
    device.find_workpiece_z_at_x() #Unknown command: "G30 X0 "
    device.find_workpiece_z_trigger() #find_workpiece_z_trigger
    device.set_xyz_as_center() #echo:Unknown command: "G52 X0   Y0   Z0 "
#    device.disconnect()
        
"""
device.disconnect()
    New Version (for firmware V2.2.0 and above)
M895 inversely obtains the front end module position via the magnetic encoder value and the module off-set value. 
M896 moves to a specified position under Fast, Line, Jump moving mode.
P0-2, corresponding to the three moving modes of Fast, Line, and Jump respectively. The default is Fast mode.
Fast mode corresponds to G0 or M2001,
Line mode corresponds to G1 or M2000, added over-limit detection of interpolation points during line mode, 
Jump mode is divided into three steps, from the current position to raise the height of H, move horizontally to the target position, and move vertically to the target position.
F corresponds to the moving speed, H corresponds to Jump height, the F default value is 3000unit/min, the H default value is 50mm. 

SampleObtain the current position
Send: ​M895​
recv: ​X:0.00 Y:320.00 Z:0.00​
Set to tech&play and setup JUMP height, ​M896 P2 F5000 H20, ​Move to the target position, ​M896 X0 Y320 Z0
"""