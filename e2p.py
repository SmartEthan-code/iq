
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
        result = os.popen(f'adb shell iwpriv ra0 e2p {i}=0\n')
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
        result = os.popen(f'adb shell iwpriv rai0 e2p {i}=0\n')
        r = result.readlines()
        print(r)
    
def offest_2g():
    # 1M/2M, 5.5M/11M
    # offset_addr_11b = ['252','253']
    # offset_value_11b = ['C8','C8']
    offset_11b = {'252':'C8', '253': 'C8'}
    # 6/9, 12/18, 24/36, 48, 54
    # offset_addr_11g = ['254','255','256','257','258']
    # offset_value_11g = ['C8', 'C6', 'C4', 'C2', '0']
    offset_11g = {'254':'C8','255':'C6','256':'C4','257':'C2','258':'0'}
    # HT/VHT20 MCS0, MCS1/2, MCS3/4, MCS5, MCS6, MCS7, MCS8, MCS9
    # offset_addr_11nac20 = ['259','25B', '25C', '25D', '25E', '25F', '260', '261']
    # offset_value_11nac20 = ['C8', 'C6', 'C4', 'C2', '0', '82', '85', '85']
    offset_11nac20 = {'259':'C8', '25B':'C6', '25C':'C4', '25D':'C2', '25E':'0', '25F':'82', '260':'86', '261':'86'}
    # HT/VHT40 MCS0, MCS1/2, MCS3/4, MCS5, MCS6, MCS7, MCS8, MCS9
    # offset_addr_11nac40 = ['262','263', '264', '265', '266', '267', '268', '269']
    # offset_value_11nac40 = ['C8', 'C6', 'C4', 'C2', '0', '82', '85', '85']
    offset_11nac40 = {'262':'C8', '263':'C6', '264':'C4', '265':'C2', '266':'0', '267':'82', '268':'86', '269':'86'}
    # HE20 MCS0, MCS1/2, MCS3/4, MCS5, MCS6, MCS7, MCS8, MCS9, MCS10, MCS11
    # offset_addr_11he20 = ['26B','26C', '26D', '26E', '26F', '270', '271', '272', '273', '274']
    # offset_value_11he20 = ['C8', 'C6', 'C4', 'C2', '0', '82', '85', '85', '89', '89']
    offset_11he20 = {'26B':'C8', '26C':'C6', '26D':'C4', '26E':'C2', '26F':'0', '270':'82', '271':'86', '272':'86', '273':'8A', '274':'8A'}
    # HE40 MCS0, MCS1/2, MCS3/4, MCS5, MCS6, MCS7, MCS8, MCS9, MCS10, MCS11
    # offset_addr_11he40 = ['275','276', '277', '278', '279', '27A', '27B', '27C', '27D', '27E']
    # offset_value_11he40 = ['C8', 'C6', 'C4', 'C2', '0', '82', '85', '85', '89', '89']
    offset_11he40 = {'275':'C8', '276':'C6', '277':'C4', '278':'C2', '279':'0', '27A':'82', '27B':'86', '27C':'86', '27D':'8A', '27E':'8A'}

    offset_2g = {**offset_11b, **offset_11g, **offset_11nac20, **offset_11nac40, **offset_11he20, **offset_11he40}

    for i in offset_2g:
        print(i,offset_2g[i])
        result = os.popen(f'adb shell iwpriv ra0 e2p {i}={offset_2g[i]}\n')
        r = result.readlines()
        print(r)

def offset_5g():
    # 6/9, 12/18, 24/36, 48, 54
    offset_11g = {'29D':'C8','29E':'C6','29F':'C4','2A0':'C2','2A1':'0'}

    # HT/VHT20 MCS0, MCS1/2, MCS3/4, MCS5, MCS6, MCS7, MCS8, MCS9
    offset_11nac20 = {'2A2':'C8', '2A4':'C6', '2A5':'C4', '2A6':'C2', '2A7':'0', '2A8':'81', '2A9':'83', '2AA':'83'}

    # HT/VHT40 MCS0, MCS1/2, MCS3/4, MCS5, MCS6, MCS7, MCS8, MCS9
    offset_11nac40 = {'2AB':'C8', '2AC':'C6', '2AD':'C4', '2AE':'C2', '2AF':'0', '2B0':'81', '2B1':'83', '2B2':'83'}

    # HT/VHT80 MCS0, MCS1/2, MCS3/4, MCS5, MCS6, MCS7, MCS8, MCS9
    offset_11nac80 = {'2B4':'C6', '2B5':'C4', '2B6':'C2', '2B7':'0', '2B8':'81', '2B9':'82', '2BA':'84', '2BB':'84'}

    # HE20 MCS0, MCS1/2, MCS3/4, MCS5, MCS6, MCS7, MCS8, MCS9, MCS10, MCS11
    offset_11he20 = {'2BF':'C8', '2C0':'C6', '2C1':'C4', '2C2':'C2', '2C3':'0', '2C4':'81', '2C5':'83', '2C6':'83', '2C7':'86', '2C8':'86'}

    # HE40 MCS0, MCS1/2, MCS3/4, MCS5, MCS6, MCS7, MCS8, MCS9, MCS10, MCS11
    offset_11he40 = {'2C9':'C8', '2CA':'C6', '2CB':'C4', '2CC':'C2', '2CD':'0', '2CE':'81', '2CF':'83', '2D0':'83', '2D1':'86', '2D2':'86'}

    # HE80 MCS0, MCS1/2, MCS3/4, MCS5, MCS6, MCS7, MCS8, MCS9, MCS10, MCS11
    offset_11he80 = {'2D3':'C6', '2D4':'C4', '2D5':'C2', '2D6':'0', '2D7':'81', '2D8':'82', '2D9':'84', '2DA':'84', '2DB':'86', '2DC':'86'}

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
    result = os.popen(f'adb shell iwpriv ra0 e2p 901=C1\n')
    r = result.readlines()
    print(r)
    result = os.popen(f'adb shell iwpriv ra0 e2p 903=C1\n')
    r = result.readlines()
    print(r)
    result = os.popen(f'adb shell iwpriv ra0 e2p 953=CE\n')
    r = result.readlines()
    print(r)
    result = os.popen(f'adb shell iwpriv ra0 e2p 78=D3\n')
    r = result.readlines()
    print(r)

rm_e2p_factory()
cali_2g_zero()
cali_5g_zero()
# offest_2g()
# offset_5g()
# tssi()
sync_e2p()
save_e2p()