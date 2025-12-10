
import os
import time
import re


def config_bin_2i5i():
    #dual band, 2g+5g, 4tx/4rx
    result = os.popen(f'adb shell iwpriv ra0 e2p 190=0001\n') #band0 enable, band1 disable
    r = result.readlines()
    print(r)
    result = os.popen(f'adb shell iwpriv ra0 e2p 191=0022\n') #band2 5g, band0 4TX
    r = result.readlines()
    print(r)
    result = os.popen(f'adb shell iwpriv ra0 e2p 192=0020\n') #band1 TX NA, band2 4TX
    r = result.readlines()
    print(r)
    result = os.popen(f'adb shell iwpriv ra0 e2p 193=0004\n') #band0 4RX, band1 RX NA
    r = result.readlines()
    print(r)
    result = os.popen(f'adb shell iwpriv ra0 e2p 194=0024\n') #band2 4RX, band0 4S
    r = result.readlines()
    print(r)
    result = os.popen(f'adb shell iwpriv ra0 e2p 195=0020\n') #band1 0S, band2 4S
    r = result.readlines()
    print(r)

def config_bin_2i6i():
    #dual band, 2g+5g, 4tx/4rx
    result = os.popen(f'adb shell iwpriv ra0 e2p 190=0001\n') #band0 enable, band1 disable
    r = result.readlines()
    print(r)
    result = os.popen(f'adb shell iwpriv ra0 e2p 191=0023\n') #band2 6g, band0 4TX
    r = result.readlines()
    print(r)
    result = os.popen(f'adb shell iwpriv ra0 e2p 192=0020\n') #band1 TX NA, band2 4TX
    r = result.readlines()
    print(r)
    result = os.popen(f'adb shell iwpriv ra0 e2p 193=0004\n') #band0 4RX, band1 RX NA
    r = result.readlines()
    print(r)
    result = os.popen(f'adb shell iwpriv ra0 e2p 194=0024\n') #band2 4RX, band0 4S
    r = result.readlines()
    print(r)
    result = os.popen(f'adb shell iwpriv ra0 e2p 195=0020\n') #band1 0S, band2 4S
    r = result.readlines()
    print(r)

def config_bin_2i5e():
    #dual band, 2g+5g, 4tx/4rx
    result = os.popen(f'adb shell iwpriv ra0 e2p 190=0001\n') #band0 enable, band1 disable
    r = result.readlines()
    print(r)
    result = os.popen(f'adb shell iwpriv ra0 e2p 191=0022\n') #band2 5g, band0 4TX
    r = result.readlines()
    print(r)
    result = os.popen(f'adb shell iwpriv ra0 e2p 192=0020\n') #band1 TX NA, band2 4TX
    r = result.readlines()
    print(r)
    result = os.popen(f'adb shell iwpriv ra0 e2p 193=0004\n') #band0 4RX, band1 RX NA
    r = result.readlines()
    print(r)
    result = os.popen(f'adb shell iwpriv ra0 e2p 194=0024\n') #band2 4RX, band0 4S
    r = result.readlines()
    print(r)
    result = os.popen(f'adb shell iwpriv ra0 e2p 195=0020\n') #band1 0S, band2 4S
    r = result.readlines()
    print(r)
    result = os.popen(f'adb shell iwpriv ra0 e2p 196=002C\n') #band0 iFEM, DPD disable, TSSI on, temp C off
    r = result.readlines()
    print(r)
    result = os.popen(f'adb shell iwpriv ra0 e2p 197=0034\n') #band1 iFEM, DPD disable, TSSI off, temp C off
    r = result.readlines()
    print(r)
    result = os.popen(f'adb shell iwpriv ra0 e2p 198=000B\n') #band2 iFEM, DPD enable, TSSI on, temp C off
    r = result.readlines()
    print(r)
    result = os.popen(f'adb shell iwpriv ra0 e2p 199=0008\n') #band0 TSSI AC MODE, Log Detect, co_clk enable, eDPD disable
    r = result.readlines()
    print(r)
    result = os.popen(f'adb shell iwpriv ra0 e2p 19A=0026\n') #band0 TSSI AC MODE, Log Detect, co_clk enable, eDPD disable
    r = result.readlines()
    print(r)
    result = os.popen(f'adb shell iwpriv ra0 e2p 19B=00A6\n') #band0 TSSI AC MODE, Log Detect, co_clk enable, eDPD disable
    r = result.readlines()
    print(r)

def config_bin_2i6e():
    #dual band, 2g+5g, 4tx/4rx
    result = os.popen(f'adb shell iwpriv ra0 e2p 190=0001\n') #band0 enable, band1 disable
    r = result.readlines()
    print(r)
    result = os.popen(f'adb shell iwpriv ra0 e2p 191=0023\n') #band2 6g, band0 4TX
    r = result.readlines()
    print(r)
    result = os.popen(f'adb shell iwpriv ra0 e2p 192=0020\n') #band1 TX NA, band2 4TX
    r = result.readlines()
    print(r)
    result = os.popen(f'adb shell iwpriv ra0 e2p 193=0004\n') #band0 4RX, band1 RX NA
    r = result.readlines()
    print(r)
    result = os.popen(f'adb shell iwpriv ra0 e2p 194=0024\n') #band2 4RX, band0 4S
    r = result.readlines()
    print(r)
    result = os.popen(f'adb shell iwpriv ra0 e2p 195=0020\n') #band1 0S, band2 4S
    r = result.readlines()
    print(r)
    result = os.popen(f'adb shell iwpriv ra0 e2p 196=0008\n') #band0 iFEM, DPD enable, TSSI on, temp C off
    r = result.readlines()
    print(r)
    result = os.popen(f'adb shell iwpriv ra0 e2p 197=0008\n') #band1 iFEM, DPD enable, TSSI on, temp C off
    r = result.readlines()
    print(r)
    result = os.popen(f'adb shell iwpriv ra0 e2p 198=004B\n') #band2 eFEM, DPD enable, TSSI on, temp C off
    r = result.readlines()
    print(r)
    result = os.popen(f'adb shell iwpriv ra0 e2p 199=0008\n') #band0 TSSI AC MODE, Log Detect, co_clk enable, eDPD disable
    r = result.readlines()
    print(r)
    result = os.popen(f'adb shell iwpriv ra0 e2p 19A=0002\n') #band0 TSSI AC MODE, diode Detect, co_clk enable, eDPD disable
    r = result.readlines()
    print(r)
    result = os.popen(f'adb shell iwpriv ra0 e2p 19B=0022\n') #band0 TSSI AC MODE, diode Detect, co_clk enable, eDPD enable
    r = result.readlines()
    print(r)


def target_2g():
    result = os.popen(f'adb shell iwpriv ra0 e2p 1300=0020\n') #2C, 32x0.5=16dBm
    r = result.readlines()
    print(r)

def target_5g():
    result = os.popen(f'adb shell iwpriv ra0 e2p 1301=002B\n') # Group1, CH36-64
    r = result.readlines()
    print(r)

    result = os.popen(f'adb shell iwpriv ra0 e2p 1302=002B\n') # Group2, CH68-96
    r = result.readlines()
    print(r)

    result = os.popen(f'adb shell iwpriv ra0 e2p 1303=002B\n') # Group3, CH100-128
    r = result.readlines()
    print(r)

    result = os.popen(f'adb shell iwpriv ra0 e2p 1304=002B\n') # Group4, CH132-144
    r = result.readlines()
    print(r)

    result = os.popen(f'adb shell iwpriv ra0 e2p 1305=0028\n') # Group5, CH149-181
    r = result.readlines()
    print(r)

def target_6g():
    result = os.popen(f'adb shell iwpriv ra0 e2p 1310=002B\n') # Group1, CH1-29
    r = result.readlines()
    print(r)

    result = os.popen(f'adb shell iwpriv ra0 e2p 1311=002B\n') # Group2, CH33-61
    r = result.readlines()
    print(r)

    result = os.popen(f'adb shell iwpriv ra0 e2p 1312=002B\n') # Group3, CH65-93
    r = result.readlines()
    print(r)

    result = os.popen(f'adb shell iwpriv ra0 e2p 1313=002B\n') # Group4, CH97-125
    r = result.readlines()
    print(r)

    result = os.popen(f'adb shell iwpriv ra0 e2p 1314=0028\n') # Group5, CH129-157
    r = result.readlines()
    print(r)

    result = os.popen(f'adb shell iwpriv ra0 e2p 1315=0028\n') # Group6, CH161-189
    r = result.readlines()
    print(r)

    result = os.popen(f'adb shell iwpriv ra0 e2p 1316=0028\n') # Group7, CH193-221
    r = result.readlines()
    print(r)

    result = os.popen(f'adb shell iwpriv ra0 e2p 1317=0028\n') # Group8, CH225-233
    r = result.readlines()
    print(r)

def cali_2g_zero():
    offset_addr_20 = ['131F','1320','1321']
    offset_addr_21 = ['1322','1323','1324']
    offset_addr_22 = ['1325','1326','1327']
    offset_addr_23 = ['1328','1329','132A']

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
    offset_addr_50 = ['132B','132C','132D','132E','132F','1330','1331','1332','1333','1334']
    offset_addr_51 = ['1335','1336','1337','1338','1339','133A','133B','133C','133D','133E']
    offset_addr_52 = ['133F','1340','1341','1342','1343','1344','1345','1346','1347','1348']
    offset_addr_53 = ['1349','134A','134B','134C','134D','134E','134F','1350','1351','1352']
    
    offset5 = offset_addr_50 + offset_addr_51 +offset_addr_52+offset_addr_53

    for i in offset5:
        print(i)
        result = os.popen(f'adb shell iwpriv rai0 e2p {i}=0000\n')
        r = result.readlines()
        print(r)

def cali_6g_zero():
    offset_addr_60 = ['1375','1376','1377','1378','1379','137A','137B','137C','137D','137E','137F','1380','1381','1382','1383']
    offset_addr_61 = ['1384','1385','1386','1387','1388','1389','138A','138B','138C','138D','138E','138F','1390','1391','1392']
    offset_addr_62 = ['1393','1394','1395','1396','1397','1398','1399','139A','139B','139C','139D','139E','139F','13A0','13A1']
    offset_addr_63 = ['13A2','13A3','13A4','13A5','13A6','13A7','13A8','13A9','13AA','13AB','13AC','13AD','13AE','13AF','13B0']

    offset5 = offset_addr_60 + offset_addr_61 +offset_addr_62 + offset_addr_63

    for i in offset5:
        print(i)
        result = os.popen(f'adb shell iwpriv rai0 e2p {i}=0000\n')
        r = result.readlines()
        print(r)
    
def offest_2g():
    # 1M/2M, 5.5M/11M
    # offset_addr_11b = ['252','253']
    # offset_value_11b = ['C8','C8']
    offset_11b = {'1400':'0000', '1401': '0000'}
    # 6/9, 12/18, 24/36, 48, 54
    # offset_addr_11g = ['254','255','256','257','258']
    # offset_value_11g = ['C8', 'C6', 'C4', 'C2', '0']
    offset_11g = {'1402':'C4C6','1403':'C2C4','1404':'C1C2','1405':'00C1','1406':'C600'}
    # HT/VHT20 MCS0, MCS1/2, MCS3, MCS4, MCS5, MCS6, MCS7, MCS8, MCS9
    # offset_addr_11nac20 = ['259','25B', '25C', '25D', '25E', '25F', '260', '261']
    # offset_value_11nac20 = ['C8', 'C6', 'C4', 'C2', '0', '82', '85', '85']
    offset_11nac20 = {'1407':'00C6', '1409':'C2C4', '140A':'C1C2', '140B':'00C1', '140C':'8200', '140D':'8282', '140E':'8482', '140F':'C684', '1410':'0000'}
    # HT/VHT40 MCS0, MCS1/2, MCS3, MCS4, MCS5, MCS6, MCS7, MCS8, MCS9
    # offset_addr_11nac40 = ['262','263', '264', '265', '266', '267', '268', '269']
    # offset_value_11nac40 = ['C8', 'C6', 'C4', 'C2', '0', '82', '85', '85']
    offset_11nac40 = {'1411':'C4C6', '1412':'C2C4', '1413':'C1C2', '1414':'00C1', '1415':'8100', '1416':'8281', '1417':'8282', '1418':'0082', '1419':'0000'}
    # EHTMU20/HE20 MCS0, MCS1/2, MCS3, MCS4, MCS5, MCS6, MCS7, MCS8, MCS9, MCS10, MCS11, MCS12, MCS13
    # offset_addr_11he20 = ['26B','26C', '26D', '26E', '26F', '270', '271', '272', '273', '274']
    # offset_value_11he20 = ['C8', 'C6', 'C4', 'C2', '0', '82', '85', '85', '89', '89']
    offset_11he20 = {'141B':'C4C6', '141C':'C2C4', '141D':'C1C2', '141E':'00C1', '141F':'8200', '1420':'8281', '1421':'8282', '1422':'8682', '1423':'8686', '1424':'C686', '1425':'C686', '1426':'C686', '1427':'C686'}
    # HE40 MCS0, MCS1/2, MCS3, MCS4, MCS5, MCS6, MCS7, MCS8, MCS9, MCS10, MCS11
    # offset_addr_11he40 = ['275','276', '277', '278', '279', '27A', '27B', '27C', '27D', '27E']
    # offset_value_11he40 = ['C8', 'C6', 'C4', 'C2', '0', '82', '85', '85', '89', '89']
    offset_11he40 = {'1429':'C4C6', '142A':'C2C4', '142B':'C1C2', '142C':'00C1', '142D':'8200', '142E':'8281', '142F':'8282', '1430':'8682', '1431':'8686', '1432':'C286', '1433':'C686', '1434':'C686', '1435':'C686'}

    offset_2g = {**offset_11b, **offset_11g, **offset_11nac20, **offset_11nac40, **offset_11he20, **offset_11he40}

    for i in offset_2g:
        print(i,offset_2g[i])
        result = os.popen(f'adb shell iwpriv ra0 e2p {i}={offset_2g[i]}\n')
        r = result.readlines()
        print(r)
        
def offset_5g():
    # 6/9, 12/18, 24/36, 48, 54
    # 147C ADDITIONAL
    offset_11a = {'147C':'C687','147D':'C4C6','147E':'C2C4','147F':'C1C2','1480':'00C1','1481':'C600'}

    # HT/VHT20 MCS0, MCS1/2, MCS3, MCS4, MCS5, MCS6, MCS7, MCS8, MCS9
    offset_11nac20 = {'1482':'00C6', '1484':'C1C2', '1485':'00C1', '1486':'8100', '1487':'8281', '1488':'8282', '1489':'C682', '148A':'8200', '148B':'8200'}

    # HT/VHT40 MCS0, MCS1/2, MCS3, MCS4, MCS5, MCS6, MCS7, MCS8, MCS9
    offset_11nac40 = {'148C':'C4C6', '148D':'C2C4', '148E':'C1C2', '148F':'00C1', '1490':'8100', '1491':'8281', '1492':'8282', '1493':'0082', '1494':'0082'}

    # HT/VHT80 MCS0, MCS1/2, MCS3, MCS4, MCS5, MCS6, MCS7, MCS8, MCS9
    offset_11nac80 = {'1496':'C4C6', '1497':'C2C4', '1498':'00C2', '1499':'8100', '149A':'8181', '149B':'8281', '149C':'8282', '149D':'0082', '149E':'8200'}

    # EHTMU,HE20 MCS0, MCS1/2, MCS3, MCS4, MCS5, MCS6, MCS7, MCS8, MCS9, MCS10, MCS11
    offset_11he20 = {'14A0':'C4C6', '14A1':'C2C4', '14A2':'C1C2', '14A3':'00C1', '14A4':'8100', '14A5':'8281', '14A6':'8282', '14A7':'8482', '14A8':'8484', '14A9':'C684', '14AA':'C684', '14AB':'C684', '14AC':'C684'}

    # EHTMU,HE40 MCS0, MCS1/2, MCS3, MCS4, MCS5, MCS6, MCS7, MCS8, MCS9, MCS10, MCS11
    offset_11he40 = {'14AE':'C4C6', '14AF':'C2C4', '14B0':'C1C2', '14B1':'00C1', '14B2':'8100', '14B3':'8281', '14B4':'8282', '14B5':'8482', '14B6':'8484', '14B7':'C684', '14B8':'C684', '14B9':'C684', '14BA':'C684'}

    # EHTMU,HE80 MCS0, MCS1/2, MCS3, MCS4, MCS5, MCS6, MCS7, MCS8, MCS9, MCS10, MCS11
    offset_11he80 = {'14BC':'C4C6', '14BD':'C2C4', '14BE':'00C2', '14BF':'8100', '14C0':'8181', '14C1':'8281', '14C2':'8282', '14C3':'8482', '14C4':'8484', '14C5':'C384', '14C6':'C384', '14C7':'C384', '14C8':'C384'}

    # EHTMU,HE160 MCS0, MCS1/2, MCS3, MCS4, MCS5, MCS6, MCS7, MCS8, MCS9, MCS10, MCS11
    offset_11he160 = {'14CB':'C4C6', '14CC':'C2C4', '14CD':'00C2', '14CE':'8100', '14CF':'8181', '14D0':'8281', '14D1':'8282', '14D2':'8482', '14D3':'8484', '14D4':'C384', '14D5':'C384', '14D6':'C384', '14D7':'C384'}

    offset_5g = {**offset_11a, **offset_11nac20, **offset_11nac40, **offset_11nac80, **offset_11he20, **offset_11he40, **offset_11he80}

    for i in offset_5g:
        print(i,offset_5g[i])
        result = os.popen(f'adb shell iwpriv rai0 e2p {i}={offset_5g[i]}\n')
        r = result.readlines()
        print(r)

def offset_6g():
    # 6/9, 12/18, 24/36, 48, 54
    # 1549 ADDITIONAL
    offset_11a = {'1549':'0000', '154A':'C687','154B':'C4C6','154C':'C2C4','154D':'C1C2','154E':'00C1'}

    # EHTMU/EHTTB/HESU20/HETB MCS0, MCS1/2, MCS3, MCS4, MCS5, MCS6, MCS7, MCS8, MCS9, MCS10, MCS11, MCS12, MCS13
    offset_11axbe20 = {'154F':'00C6', '1550':'C1C2', '1551':'00C1', '1552':'8100', '1553':'8281', '1554':'8282', '1555':'C682', '1556':'8200', '1557':'8200', '1558':'8200', '1559':'8200', '155A':'8200', '155B':'8200'}

    # EHTMU/EHTTB/HESU40/HETB MCS0, MCS1/2, MCS3, MCS4, MCS5, MCS6, MCS7, MCS8, MCS9
    offset_11axbe40 = {'155D':'C4C6', '155E':'C2C4', '155F':'C1C2', '1560':'00C1', '1561':'8100', '1562':'8281', '1563':'8282', '1564':'0082', '1565':'0082', '1566':'0082', '1567':'0082', '1568':'0082', '1569':'0082'}

    # EHTMU/EHTTB/HESU80/HETB  MCS0, MCS1/2, MCS3, MCS4, MCS5, MCS6, MCS7, MCS8, MCS9
    offset_11axbe80 = {'156B':'C4C6', '156C':'C2C4', '156D':'00C2', '156E':'8100', '156F':'8181', '1570':'8281', '1571':'8282', '1572':'0082', '1573':'8200', '1574':'8200', '1575':'8200', '1576':'8200', '1577':'8200'}

    # EHTMU/EHTTB/HESU160/HETB  MCS0, MCS1/2, MCS3, MCS4, MCS5, MCS6, MCS7, MCS8, MCS9, MCS10, MCS11
    offset_11axbe160 = {'157A':'C4C6', '157B':'C2C4', '157C':'C1C2', '157D':'00C1', '157E':'8100', '157F':'8281', '1580':'8282', '1581':'8482', '1582':'8484', '1583':'C684', '1584':'C684', '1585':'C684', '1586':'C684'}

    # EHTMU/HESU320/HETB RU996x4 MCS0, MCS1/2, MCS3, MCS4, MCS5, MCS6, MCS7, MCS8, MCS9, MCS10, MCS11
    offset_11axbe320 = {'1649':'C4C6', '164A':'C2C4', '164B':'C1C2', '164C':'00C1', '164D':'8100', '164E':'8281', '164F':'8282', '1650':'8482', '1651':'8484', '1652':'C684', '1653':'C684', '1654':'C684', '1655':'C684'}

    # EHTMU/EHTTB RUpRU MCS0, MCS1/2, MCS3, MCS4, MCS5, MCS6, MCS7, MCS8, MCS9, MCS10, MCS11
    #offset_11he80 = {'14BC':'C4C6', '14BD':'C2C4', '14BE':'00C2', '14BF':'8100', '14C0':'8181', '14C1':'8281', '14C2':'8282', '14C3':'8482', '14C4':'8484', '14C5':'C384', '14C6':'C384', '14C7':'C384', '14C8':'C384'}

    offset_6g = {**offset_11a, **offset_11axbe20, **offset_11axbe40, **offset_11axbe80, **offset_11axbe160, **offset_11axbe320}

    for i in offset_6g:
        print(i,offset_6g[i])
        result = os.popen(f'adb shell iwpriv rai0 e2p {i}={offset_6g[i]}\n')
        r = result.readlines()
        print(r)

def tssi_2g():
    # eTSSI DC mode
    tssi_2_he = {'DB6':'59', 'DB7':'F2', 'DB8':'56', 'DB9':'F4', 'DBA':'5A', 'DBB':'F1', 'DBC':'54', 'DBD':'F6'}
    tssi_2_hl = {'DBE':'00', 'DBF':'00', 'DC0':'00', 'DC1':'00', 'DC2':'00', 'DC3':'00', 'DC4':'00', 'DC5':'00'}

    tssi_2 = {**tssi_2_he, **tssi_2_hl}

    for i in tssi_2:
        print(i,tssi_2[i])
        result = os.popen(f'adb shell iwpriv rai0 e2p {i}={tssi_2[i]}\n')
        r = result.readlines()
        print(r)

def tssi_5g():
    # eTSSI AC mode
    tssi_50_he = {'DC6':'42', 'DC7':'BE', 'DC8':'42', 'DC9':'C0', 'DCA':'42', 'DCB':'BE', 'DCC':'42', 'DCD':'BE', 'DCE':'42', 'DCF':'C1'}
    tssi_51_he = {'DD0':'42', 'DD1':'C0', 'DD2':'42', 'DD3':'C3', 'DD4':'42', 'DD5':'C2', 'DD6':'42', 'DD7':'C4', 'DD8':'42', 'DD9':'C6'}
    tssi_52_he = {'DDA':'42', 'DDB':'BF', 'DDC':'42', 'DDD':'C0', 'DDE':'42', 'DDF':'C0', 'DE0':'42', 'DE1':'C2', 'DE2':'42', 'DE3':'C4'}
    tssi_53_he = {'DE4':'42', 'DE5':'BE', 'DE6':'42', 'DE7':'BF', 'DE8':'42', 'DE9':'BE', 'DEA':'42', 'DEB':'BF', 'DEC':'42', 'DED':'C1'}
    tssi_50_hl = {'DF8':'00', 'DF9':'00', 'DFA':'00', 'DFB':'00', 'DFC':'00', 'DFD':'00', 'DFE':'00', 'DFF':'00', 'E00':'00', 'E01':'00'}
    tssi_51_hl = {'E02':'00', 'E03':'00', 'E04':'00', 'E05':'00', 'E06':'00', 'E07':'00', 'E08':'00', 'E09':'00', 'E0A':'00', 'E0B':'00'}
    tssi_52_hl = {'E0C':'00', 'E0D':'00', 'D0E':'00', 'E0F':'00', 'E10':'00', 'E11':'00', 'E12':'00', 'E13':'00', 'E14':'00', 'E15':'00'}
    tssi_53_hl = {'E16':'00', 'E17':'00', 'E18':'00', 'E19':'00', 'E1A':'00', 'E1B':'00', 'E1C':'00', 'E1D':'00', 'E1E':'00', 'E1F':'00'}

    tssi_5 = {**tssi_50_he, **tssi_51_he, **tssi_52_he, **tssi_53_he}

    for i in tssi_5:
        print(i,tssi_5[i])
        result = os.popen(f'adb shell iwpriv rai0 e2p {i}={tssi_5[i]}\n')
        r = result.readlines()
        print(r)

def feedback_loss_5g():
    # feedback loss is required in AC mode only
    fbl_50 = {'1C00':'35', '1C01':'35', '1C02':'32'}
    fbl_51 = {'1C03':'34', '1C04':'34', '1C05':'31'}
    fbl_52 = {'1C06':'35', '1C07':'35', '1C08':'32'}
    fbl_53 = {'1C09':'35', '1C0A':'36', '1C0B':'33'}
    fbl_54 = {'1C0C':'35', '1C0D':'36', '1C0E':'33'}

    fbl_5 = {**fbl_50, **fbl_51, **fbl_52, **fbl_53, **fbl_54}

    for i in fbl_5:
        print(i,fbl_5[i])
        result = os.popen(f'adb shell iwpriv rai0 e2p {i}={fbl_5[i]}\n')
        r = result.readlines()
        print(r)

def tssi_6g():
    # eTSSI AC mode
    tssi_60_he = {'E42':'40', 'E43':'C1', 'E44':'40', 'E45':'C0', 'E46':'40', 'E47':'C0', 'E48':'40', 'E49':'C1', 'E4A':'40', 'E4B':'C0', 'E4C':'40', 'E4D':'C2', 'E4E':'40', 'E4F':'C4', 'E50':'40', 'E51':'C5'}
    tssi_61_he = {'E52':'40', 'E43':'C1', 'E44':'40', 'E45':'C0', 'E46':'40', 'E47':'C0', 'E48':'40', 'E49':'C1', 'E4A':'40', 'E4B':'C0', 'E4C':'40', 'E4D':'C2', 'E4E':'40', 'E4F':'C4', 'E50':'40', 'E51':'C5'}


    tssi_6 = {**tssi_60_he, **tssi_61_he, **tssi_62_he, **tssi_63_he}

    for i in tssi_6:
        print(i,tssi_6[i])
        result = os.popen(f'adb shell iwpriv rai0 e2p {i}={tssi_6[i]}\n')
        r = result.readlines()
        print(r)

def feedback_loss_6g():
    # feedback loss is required in AC mode only
    fbl_60 = {'1C00':'35', '1C01':'35', '1C02':'32'}
    fbl_61 = {'1C03':'34', '1C04':'34', '1C05':'31'}
    fbl_62 = {'1C06':'35', '1C07':'35', '1C08':'32'}
    fbl_63 = {'1C09':'35', '1C0A':'36', '1C0B':'33'}
    fbl_64 = {'1C0C':'35', '1C0D':'36', '1C0E':'33'}

    fbl_6 = {**fbl_60, **fbl_61, **fbl_62, **fbl_63, **fbl_64}

    for i in fbl_6:
        print(i,fbl_6[i])
        result = os.popen(f'adb shell iwpriv rai0 e2p {i}={fbl_6[i]}\n')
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




rm_e2p_factory()
config_bin_2i5e()
target_2g()
# target_5g()
# cali_2g_zero()
# cali_5g_zero()
# offest_2g()
# offset_5g()
sync_e2p()
save_e2p()