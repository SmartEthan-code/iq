
import os
import time
import re


def cali_2g_zero():
    offset_addr_20 = ['308','309','30A','30B','30C','30D','30E','30F','310']
    offset_addr_21 = ['311','312','313','314','315','316','317','318','319']
    offset_addr_22 = ['31A','31B','31C','31D','31E','31F','320','321','322']
    offset_addr_23 = ['323','324','325','326','327','328','329','32A','32B']


    offset2 = offset_addr_20 + offset_addr_21 +offset_addr_22+offset_addr_23

    result = os.popen('adb shell ifconfig\n')
    r = result.readlines()
    print(r)
    for i in offset2:
        print(i)
        result = os.popen(f'adb shell iwpriv ra0 e2p {i}=0000\n')
        r = result.readlines()
        print(r)
    
def cali_5g_zero():
    offset_addr_50 = ['386','387','388','389','38A','38B','38C','38D','38E','38F','390','391','398','399','39A','39B','39C','39D','39E','39F','3A0','3A1','3A2','3A3','3A4','3A5','3A6','3A7','3A8','3A9','3AA','3AB','3AC','3AD','3AE','3AF']
    offset_addr_51 = ['3B6','3B7','3B8','3B9','3BA','3BB','3BC','3BD','3BE','3BF','3C0','3C1','3C8','3C9','3CA','3CB','3CC','3CD','3CE','3CF','3D0','3D1','3D2','3D3','3D4','3D5','3D6','3D7','3D8','3D9','3DA','3DB','3DC','3DD','3DE','3DF']
    offset_addr_52 = ['3E6','3E7','3E8','3E9','3EA','3EB','3EC','3ED','3EE','3EF','3F0','3F1','3F8','3F9','39A','3FB','3FC','3FD','3FE','3FF','400','401','402','403','404','405','406','407','408','409','40A','40B','40C','40D','40E','40F']
    offset_addr_53 = ['416','417','418','419','41A','41B','41C','41D','41E','41F','420','421','428','429','42A','42B','42C','42D','42E','42F','430','431','432','433','434','435','436','437','438','439','43A','43B','43C','43D','43E','43F']

    offset5 = offset_addr_50 + offset_addr_51 +offset_addr_52+offset_addr_53

    for i in offset5:
        print(i)
        result = os.popen(f'adb shell iwpriv rai0 e2p {i}=0000\n')
        r = result.readlines()
        print(r)
    
def offest_2g():
    # 1M/2M, 5.5M/11M
    # offset_addr_11b = ['252','253']
    # offset_value_11b = ['C8','C8']
    offset_11b = {'252':'C6C6', '253': 'C6C6'}
    # 6/9, 12/18, 24/36, 48, 54
    # offset_addr_11g = ['254','255','256','257','258']
    # offset_value_11g = ['C8', 'C6', 'C4', 'C2', '0']
    offset_11g = {'254':'C4C6','255':'C2C4','256':'C1C2','257':'00C1','258':'C600'}
    # HT/VHT20 MCS0, MCS1/2, MCS3/4, MCS5, MCS6, MCS7, MCS8, MCS9
    # offset_addr_11nac20 = ['259','25B', '25C', '25D', '25E', '25F', '260', '261']
    # offset_value_11nac20 = ['C8', 'C6', 'C4', 'C2', '0', '82', '85', '85']
    offset_11nac20 = {'259':'00C6', '25B':'C2C4', '25C':'C1C2', '25D':'00C1', '25E':'8200', '25F':'8282', '260':'8482', '261':'C684'}
    # HT/VHT40 MCS0, MCS1/2, MCS3/4, MCS5, MCS6, MCS7, MCS8, MCS9
    # offset_addr_11nac40 = ['262','263', '264', '265', '266', '267', '268', '269']
    # offset_value_11nac40 = ['C8', 'C6', 'C4', 'C2', '0', '82', '85', '85']
    offset_11nac40 = {'262':'C4C6', '263':'C2C4', '264':'C1C2', '265':'00C1', '266':'8100', '267':'8281', '268':'8282', '269':'0082'}
    # HE20 MCS0, MCS1/2, MCS3/4, MCS5, MCS6, MCS7, MCS8, MCS9, MCS10, MCS11
    # offset_addr_11he20 = ['26B','26C', '26D', '26E', '26F', '270', '271', '272', '273', '274']
    # offset_value_11he20 = ['C8', 'C6', 'C4', 'C2', '0', '82', '85', '85', '89', '89']
    offset_11he20 = {'26B':'C4C6', '26C':'C2C4', '26D':'C1C2', '26E':'00C1', '26F':'8200', '270':'8281', '271':'8282', '272':'8682', '273':'8686', '274':'C686'}
    # HE40 MCS0, MCS1/2, MCS3/4, MCS5, MCS6, MCS7, MCS8, MCS9, MCS10, MCS11
    # offset_addr_11he40 = ['275','276', '277', '278', '279', '27A', '27B', '27C', '27D', '27E']
    # offset_value_11he40 = ['C8', 'C6', 'C4', 'C2', '0', '82', '85', '85', '89', '89']
    offset_11he40 = {'275':'C4C6', '276':'C2C4', '277':'C1C2', '278':'00C1', '279':'8200', '27A':'8281', '27B':'8282', '27C':'8682', '27D':'8686', '27E':'C286'}

    offset_2g = {**offset_11b, **offset_11g, **offset_11nac20, **offset_11nac40, **offset_11he20, **offset_11he40}

    for i in offset_2g:
        print(i,offset_2g[i])
        result = os.popen(f'adb shell iwpriv ra0 e2p {i}={offset_2g[i]}\n')
        r = result.readlines()
        print(r)
        
def offset_5g():
    # 6/9, 12/18, 24/36, 48, 54
    # 29C ADDITIONAL
    offset_11g = {'29C':'C687','29D':'C4C6','29E':'C2C4','29F':'C1C2','2A0':'00C1','2A1':'C600'}

    # HT/VHT20 MCS0, MCS1/2, MCS3/4, MCS5, MCS6, MCS7, MCS8, MCS9
    offset_11nac20 = {'2A2':'00C6', '2A4':'C2C4', '2A5':'C1C2', '2A6':'00C1', '2A7':'8100', '2A8':'8281', '2A9':'8282', '2AA':'C682'}

    # HT/VHT40 MCS0, MCS1/2, MCS3/4, MCS5, MCS6, MCS7, MCS8, MCS9
    offset_11nac40 = {'2AB':'C4C6', '2AC':'C2C4', '2AD':'C1C2', '2AE':'00C1', '2AF':'8100', '2B0':'8281', '2B1':'8282', '2B2':'0082'}

    # HT/VHT80 MCS0, MCS1/2, MCS3/4, MCS5, MCS6, MCS7, MCS8, MCS9
    offset_11nac80 = {'2B4':'C4C6', '2B5':'C2C4', '2B6':'00C2', '2B7':'8100', '2B8':'8181', '2B9':'8281', '2BA':'8282', '2BB':'0082'}

    # HE20 MCS0, MCS1/2, MCS3/4, MCS5, MCS6, MCS7, MCS8, MCS9, MCS10, MCS11
    offset_11he20 = {'2BF':'C4C6', '2C0':'C2C4', '2C1':'C1C2', '2C2':'00C1', '2C3':'8100', '2C4':'8281', '2C5':'8282', '2C6':'8482', '2C7':'8484', '2C8':'C684'}

    # HE40 MCS0, MCS1/2, MCS3/4, MCS5, MCS6, MCS7, MCS8, MCS9, MCS10, MCS11
    offset_11he40 = {'2C9':'C4C6', '2CA':'C2C4', '2CB':'C1C2', '2CC':'00C1', '2CD':'8100', '2CE':'8281', '2CF':'8282', '2D0':'8482', '2D1':'8484', '2D2':'C684'}

    # HE80 MCS0, MCS1/2, MCS3/4, MCS5, MCS6, MCS7, MCS8, MCS9, MCS10, MCS11
    offset_11he80 = {'2D3':'C4C6', '2D4':'C2C4', '2D5':'00C2', '2D6':'8100', '2D7':'8181', '2D8':'8281', '2D9':'8282', '2DA':'8482', '2DB':'8484', '2DC':'C384'}

    offset_5g = {**offset_11g, **offset_11nac20, **offset_11nac40, **offset_11nac80, **offset_11he20, **offset_11he40, **offset_11he80}

    for i in offset_5g:
        print(i,offset_5g[i])
        result = os.popen(f'adb shell iwpriv rai0 e2p {i}={offset_5g[i]}\n')
        r = result.readlines()
        print(r)

def sync_e2p():
    result = os.popen('adb shell iwpriv ra0 set bufferMode=2\n')
    r = result.readlines()
    print(r)
    time.sleep(2)
    result = os.popen('adb shell ated -i ra0 -c "sync eeprom all"\n')
    r = result.readlines()
    print(r)
    time.sleep(5)
    result = os.popen('adb shell iwpriv ra0 set bufferLoadFromCalFree=1\n')
    r = result.readlines()
    print(r)
    time.sleep(2)
    result = os.popen('adb shell iwpriv ra0 set bufferWriteBack=4\n')
    r = result.readlines()
    print(r)
    time.sleep(2)
    result = os.popen('adb shell sync\n')
    r = result.readlines()
    print(r)
    time.sleep(2)

def save_e2p():
    result = os.popen(f'adb shell md5sum /mnt/vendor/nvcfg/e2p')
    # print(result)
    r = result.readlines()
    print(r)
    result = re.findall('(\w+) ', str(r))[0]
    print(result)
    path = os.getcwd()
    print(path)
    os.popen(f'echo {result} >{path}\e2p.md5')
    result = os.popen(f'adb push {path}\e2p.md5 /mnt/vendor/nvcfg\n')
    r = result.readlines()
    print(r)
    result = os.popen(f'adb shell ifconfig ra0 down\n')
    r = result.readlines()
    print(r)
    result = os.popen(f'adb shell ifconfig ra1 down\n')
    r = result.readlines()
    print(r)
    result = os.popen(f'adb shell ifconfig ra2 down\n')
    r = result.readlines()
    print(r)
    result = os.popen(f'adb shell ifconfig ra3 down\n')
    r = result.readlines()
    print(r)
    result = os.popen(f'adb shell ifconfig ra4 down\n')
    r = result.readlines()
    print(r)
    result = os.popen(f'adb shell ifconfig rai0 down\n')
    r = result.readlines()
    print(r)
    result = os.popen(f'adb shell ifconfig rai1 down\n')
    r = result.readlines()
    print(r)
    result = os.popen(f'adb shell ifconfig rai2 down\n')
    r = result.readlines()
    print(r)
    result = os.popen(f'adb shell ifconfig rai3 down\n')
    r = result.readlines()
    print(r)
    result = os.popen(f'adb shell ifconfig rai4 down\n')
    r = result.readlines()
    print(r)
    result = os.popen(f'adb shell ifconfig ra0 up\n')
    r = result.readlines()
    print(r)
    time.sleep(10)
    result = os.popen(f'adb shell ifconfig rai0 up\n')
    r = result.readlines()
    print(r)
    time.sleep(10)

def rm_e2p_factory():
    result = os.popen(f'adb shell rm /swr/configs_backup/factory/e2p*')
    # print(result)
    r = result.readlines()
    print(r)
    result = os.popen(f'adb shell rm /swr/backup/factory/e2p*')
    # print(result)
    r = result.readlines()
    print(r)
    result = os.popen(f'adb shell rm /configs/factory/e2p*')
    # print(result)
    r = result.readlines()
    print(r)

def tssi():
    # result = os.popen(f'adb shell iwpriv ra0 e2p 901=C3C0\n')
    # r = result.readlines()
    # print(r)
    # result = os.popen(f'adb shell iwpriv ra0 e2p 903=43C0\n')
    # r = result.readlines()
    # print(r)
    # result = os.popen(f'adb shell iwpriv ra0 e2p 953=41CD\n')
    # r = result.readlines()
    # print(r)

    result = os.popen(f'adb shell iwpriv ra0 e2p 93D=C0CC\n')
    r = result.readlines()
    print(r)

    result = os.popen(f'adb shell iwpriv ra0 e2p 943=40CB\n')
    r = result.readlines()
    print(r)
    
    result = os.popen(f'adb shell iwpriv ra0 e2p 945=40CC\n')
    r = result.readlines()
    print(r)

    result = os.popen(f'adb shell iwpriv ra0 e2p 947=00CC\n')
    r = result.readlines()
    print(r)

    result = os.popen(f'adb shell iwpriv ra0 e2p 995=40D2\n')
    r = result.readlines()
    print(r)
    
    result = os.popen(f'adb shell iwpriv ra0 e2p 99B=C0D2\n')
    r = result.readlines()
    print(r)

    result = os.popen(f'adb shell iwpriv ra0 e2p 99D=40D2\n')
    r = result.readlines()
    print(r)

    result = os.popen(f'adb shell iwpriv ra0 e2p 99F=02D3\n')
    r = result.readlines()
    print(r)

def target_2g():
    result = os.popen(f'adb shell iwpriv ra0 e2p 2FC=0022\n')
    r = result.readlines()
    print(r)
    result = os.popen(f'adb shell iwpriv ra0 e2p 2FF=0022\n')
    r = result.readlines()
    print(r)
    result = os.popen(f'adb shell iwpriv ra0 e2p 302=0022\n')
    r = result.readlines()
    print(r)
    result = os.popen(f'adb shell iwpriv ra0 e2p 305=0022\n')
    r = result.readlines()
    print(r)


def target_5g():
    target5 = '22'
    target_power01_5g = ['34B','34C','34D','34E','34F','350','351','357','358','359','35A','35B','35C','35D']
    target_power23_5g = ['363','364','365','366','367','368','369','36F','370','371','372','373','374','375']

    target_power_5g = target_power01_5g + target_power23_5g
    # target_power_5g =  target_power01_5g


    for i in target_power_5g:
        print(i)
        result = os.popen(f'adb shell iwpriv rai0 e2p {i}={target5+target5}\n')
        r = result.readlines()
        print(r)

    result = os.popen(f'adb shell iwpriv ra0 e2p 352=00{target5}\n')
    r = result.readlines()
    print(r)

    result = os.popen(f'adb shell iwpriv ra0 e2p 35E=00{target5}\n')
    r = result.readlines()
    print(r)

    result = os.popen(f'adb shell iwpriv ra0 e2p 36A=00{target5}\n')
    r = result.readlines()
    print(r)

    result = os.popen(f'adb shell iwpriv ra0 e2p 376=00{target5}\n')
    r = result.readlines()
    print(r)


    # result = os.popen(f'adb shell iwpriv ra0 e2p 352=0025\n')
    # r = result.readlines()
    # print(r)

    # result = os.popen(f'adb shell iwpriv ra0 e2p 35E=0025\n')
    # r = result.readlines()
    # print(r)

    # result = os.popen(f'adb shell iwpriv ra0 e2p 36A=0025\n')
    # r = result.readlines()
    # print(r)

    # result = os.popen(f'adb shell iwpriv ra0 e2p 376=0025\n')
    # r = result.readlines()
    # print(r)


    # target_power_5g = ['363','364','365','366','367','368','369','36A','36F','370','371','372','373','374','375','34B','34C','34D','34E','34F','350','351','357','358','359','35A','35B','35C','35D']

    # for i in target_power_5g:
    #     print(i)
    #     result = os.popen(f'adb shell iwpriv rai0 e2p {i}=2424\n')
    #     r = result.readlines()
    #     print(r)

    # result = os.popen(f'adb shell iwpriv ra0 e2p 376=0024\n')
    # r = result.readlines()
    # print(r)
    # result = os.popen(f'adb shell iwpriv ra0 e2p 352=0024\n')
    # r = result.readlines()
    # print(r)
    # result = os.popen(f'adb shell iwpriv ra0 e2p 78=0000\n')
    # r = result.readlines()
    # print(r)

rm_e2p_factory()
target_2g()
target_5g()
cali_2g_zero()
cali_5g_zero()
offest_2g()
offset_5g()
# tssi()
sync_e2p()
save_e2p()