import paramiko
import pyvisa
import time
import csv
from datetime import datetime
from typing import Tuple, List

class DFSSensitivityTest:
    def __init__(self, device_ip: str, device_username: str, device_password: str,
                 visa_address: str):
        """
        初始化DFS灵敏度测试类
        
        Args:
            device_ip: 测试设备IP地址
            device_username: SSH登录用户名
            device_password: SSH登录密码
            visa_address: 测试仪器的VISA地址
        """
        self.device_ip = device_ip
        self.device_username = device_username
        self.device_password = device_password
        self.visa_address = visa_address
        self.ssh_client = None
        self.visa_rm = None
        self.instrument = None

    def connect_device(self) -> bool:
        """
        连接测试设备
        
        Returns:
            bool: 连接是否成功
        """
        try:
            self.ssh_client = paramiko.SSHClient()
            self.ssh_client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
            self.ssh_client.connect(
                self.device_ip,
                username=self.device_username,
                password=self.device_password
            )
            return True
        except Exception as e:
            print(f"连接设备失败: {str(e)}")
            return False

    def list_visa_resources(self) -> list:
        """列出系统中所有可用的VISA资源"""
        try:
            # 尝试不同后端查找VISA资源
            backends = ['@py', '@ni', '']
            for backend in backends:
                try:
                    rm = pyvisa.ResourceManager(backend)
                    resources = rm.list_resources()
                    if resources:
                        print(f"使用{backend or '默认'}后端找到VISA资源: {resources}")
                        return resources
                except Exception as e:
                    print(f"尝试{backend or '默认'}后端失败: {str(e)}")
            
            print("\n未找到任何VISA资源，请检查:")
            print("1. 仪器是否已开机并正确连接")
            print("2. NI-VISA或Keysight VISA驱动是否已安装")
            print("3. 如果是USB连接，检查设备管理器中的仪器是否显示")
            print("4. 如果是LAN连接，检查IP地址和防火墙设置")
            return []
        except Exception as e:
            print(f"列举VISA资源失败: {str(e)}")
            return []

    def connect_instrument(self) -> bool:
        """
        连接测试仪器并进行初始化设置
        
        Returns:
            bool: 连接和设置是否成功
        """
        try:
            print("尝试连接仪器...")
            print(f"可用VISA资源: {self.list_visa_resources()}")
            
            self.visa_rm = pyvisa.ResourceManager()
            print(f"尝试连接地址: {self.visa_address}")
            self.instrument = self.visa_rm.open_resource(self.visa_address)
            print("仪器连接成功")
            
            # 仪器初始化设置
            commands = [
                "CHAN1;GPRF",  # 设置模式
                "ROUT1;PORT:RES:ADD RF1A,VSG11",  # 设置发射端口
                
                # 创建和配置线损表
                "MEM:TABLE '1';MEM:TABLE:DEFINE 'FREQ,LOSS'",
                "MEM:TABLE '1';MEM:TABLE:INSert:POINt 5505MHz,25.2",
                "VSG1;RFC:STAT ON,RF1A",  # 打开线损
                "VSG1;RFC:USE '1',RF1A",  # 使用线损表
                "MEMory:TABLe '1';MEMory:TABLe:STORe",  # 保存线损表
                
                # 设置频率和功率
                "VSG1;FREQ:cent 5505000000",  # 5500MHz
                "VSG1;POW:lev -60",  # 初始功率
                "VSG1;MOD:STAT 0",  # 设置信号模式
                "VSG1;POW:STAT 1"  # 打开发射端口
            ]
            
            for cmd in commands:
                self.instrument.write(cmd)
                time.sleep(0.1)  # 命令间短暂延时
            
            return True
        except Exception as e:
            print(f"仪器连接或初始化失败: {str(e)}")
            return False

    def set_dfs_config(self) -> bool:
        """
        设置DFS测试配置
        
        Returns:
            bool: 配置是否成功
        """
        try:
            # 设置DFS配置
            command = "mwctl rai0 set DfsrxCtrl=100:0"
            stdin, stdout, stderr = self.ssh_client.exec_command(command)
            error = stderr.read().decode()
            if error:
                print(f"设置DFS配置失败: {error}")
                return False
            
            # 重置统计数据
            reset_cmd = "mwctl phy phy0 mac 830A5DFC=0"
            stdin, stdout, stderr = self.ssh_client.exec_command(reset_cmd)
            reset_error = stderr.read().decode()
            if reset_error:
                print(f"重置统计数据失败: {reset_error}")
                return False
                
            return True
        except Exception as e:
            print(f"执行DFS配置命令失败: {str(e)}")
            return False

    def set_instrument_power(self, power_level: float) -> bool:
        """
        设置仪器发射功率
        
        Args:
            power_level: 目标发射功率值（dBm）
        
        Returns:
            bool: 设置是否成功
        """
        try:
            # 设置目标功率
            self.instrument.write(f":POWer {power_level}")
            return True
        except Exception as e:
            print(f"设置发射功率失败: {str(e)}")
            return False

    def get_power_data(self, command: str) -> str:
        """
        执行功率数据查询命令并解析结果
        
        Args:
            command: 查询命令
            
        Returns:
            str: 冒号后的原始数据字符串
        """
        try:
            stdin, stdout, stderr = self.ssh_client.exec_command(command)
            raw_data = stdout.read().decode().strip()
            error = stderr.read().decode()
            
            if error:
                print(f"执行命令{command}失败: {error}")
                return "N/A"
            
            if ":" in raw_data:
                return raw_data.split(":")[1].strip()
            
            print(f"无效的数据格式: {raw_data}")
            return "N/A"
            
        except Exception as e:
            print(f"执行命令{command}失败: {str(e)}")
            return "N/A"

    def check_device_stats(self, target_power: float = None) -> Tuple[bool, float, dict]:
        """
        检查设备接收统计数据并计算灵敏度值，最多重试3次
        
        Args:
            target_power: 目标功率值，用于比较灵敏度差异（可选）
            
        Returns:
            Tuple[bool, float, dict]: (是否通过测试, 灵敏度值dBm, 功率数据字典)
        """
        max_retries = 3
        best_result = None
        
        for attempt in range(max_retries):
            try:
                print(f"\n尝试 #{attempt + 1} 获取统计数据...")
                
                # 获取灵敏度数据
                command = "mwctl phy phy1 mac 830403e0"
                stdin, stdout, stderr = self.ssh_client.exec_command(command)
                raw_data = stdout.read().decode().strip()
                error = stderr.read().decode()
                
                if error:
                    print(f"获取统计数据失败: {error}")
                    continue
                
                # 解析灵敏度
                sensitivity = 0.0
                if ":" in raw_data:
                    hex_value = raw_data.split(":")[1].strip()
                    if len(hex_value) >= 2:
                        dec_value = int(hex_value[:2], 16)
                        sensitivity = dec_value - 256
                        passed = sensitivity < 0
                    else:
                        print(f"无效的统计数据格式: {raw_data}")
                        continue
                
                # 获取十二组功率数据
                power_data = {
                    "Power[-92]": self.get_power_data("mwctl phy phy0 mac 83041000"),
                    "Power[-92,-89]": self.get_power_data("mwctl phy phy0 mac 83041004"),
                    "Power[-89,-86]": self.get_power_data("mwctl phy phy0 mac 83041008"),
                    "Power[-86,-83]": self.get_power_data("mwctl phy phy0 mac 8304100C"),
                    "Power[-83,-80]": self.get_power_data("mwctl phy phy0 mac 83041010"),
                    "Power[-80,-75]": self.get_power_data("mwctl phy phy0 mac 83041014"),
                    "Power[-75,-70]": self.get_power_data("mwctl phy phy0 mac 83041018"),
                    "Power[-70,-65]": self.get_power_data("mwctl phy phy0 mac 8304101C"),
                    "Power[-65,-60]": self.get_power_data("mwctl phy phy0 mac 83041020"),
                    "Power[-60,-55]": self.get_power_data("mwctl phy phy0 mac 83041024"),
                    "Power[-55,-50]": self.get_power_data("mwctl phy phy0 mac 83041028"),
                    "Power[-50]": self.get_power_data("mwctl phy phy0 mac 8304102C")
                }
                
                # 计算功率差异（如果提供了目标功率）
                power_diff = abs(sensitivity - target_power) if target_power else 0.0
                
                # 判断测试结果
                if target_power:
                    passed = power_diff <= 5.0  # 差异不超过5dB
                else:
                    passed = sensitivity < 0  # 原始通过标准
                
                current_result = (passed, sensitivity, power_data)
                
                # 打印调试信息
                print(f"灵敏度值: {sensitivity}dBm")
                if target_power:
                    print(f"目标功率: {target_power}dBm, 差异: {power_diff:.2f}dB")
                print("功率数据原始值:")
                for name, value in power_data.items():
                    print(f"  {name}: {value}")
                print(f"测试结果: {'通过' if passed else '失败'}")
                
                # 如果通过测试，立即返回结果
                if passed:
                    return current_result
                    
                # 保存最佳结果（功率差异最小的）
                if best_result is None or (target_power and power_diff < abs(best_result[1] - target_power)):
                    best_result = current_result
                    
                # 如果不是最后一次尝试，等待一段时间后重试
                if attempt < max_retries - 1:
                    time.sleep(1)  # 等待1秒后重试
                
            except Exception as e:
                print(f"检查统计数据时发生异常: {str(e)}")
                continue
        
        # 所有尝试都失败，返回最佳结果（标记为失败）
        if best_result:
            return (False, best_result[1], best_result[2])
        return (False, 0.0, {})

    def run_sensitivity_test(self, 
                           start_power: float,
                           end_power: float,
                           step: float,
                           test_duration: float = 5.0) -> Tuple[float, list]:
        """
        运行灵敏度测试
        
        Args:
            start_power: 起始功率（dBm）
            end_power: 结束功率（dBm）
            step: 功率步进值（dB）
            test_duration: 每个功率等级的测试时间（秒）
        
        Returns:
            Tuple[float, list]: (最后一个通过测试的功率值, 测试数据记录)
        """
        if not self.connect_device():
            return float('nan')
            
        if not self.connect_instrument():
            self.ssh_client.close()
            return float('nan')
            
        if not self.set_dfs_config():
            self.cleanup()
            return float('nan')

        current_power = start_power
        last_pass_power = float('nan')
        test_records = []

        try:
            while current_power >= end_power:
                print(f"\n测试功率等级: {current_power} dBm")
                
                if not self.set_instrument_power(current_power):
                    print(f"功率设置验证失败，终止测试")
                    break
                
                # 等待仪器稳定和测试时间
                time.sleep(1.0)  # 额外增加1秒等待仪器稳定
                # print(f"开始{test_duration}秒测试...")
                time.sleep(test_duration)
                
                # 检查测试结果（传入当前功率用于比较）
                result = self.check_device_stats(current_power)
                if not isinstance(result, tuple) or len(result) != 3:
                    print(f"无效的测试结果格式: {result}")
                    break
                passed, sensitivity, power_data = result
                power_diff = sensitivity - current_power
                
                print(f"测试结果: {'通过' if passed else '失败'}")
                print(f"灵敏度值: {sensitivity}dBm")
                print("功率数据:")
                for name, value in power_data.items():
                    print(f"  {name}: {value}")
                
                # 记录测试数据
                record = {
                    'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                    'power_level': current_power,
                    'passed': passed,
                    'sensitivity': sensitivity,
                    'power_diff': power_diff
                }
                record.update(power_data)  # 添加功率数据
                test_records.append(record)
                
                if not passed:
                    print(f"测试失败，终止测试")
                    break
                    
                last_pass_power = current_power
                current_power -= step  # 降低功率继续测试
                
        finally:
            self.cleanup()
            
        return last_pass_power, test_records

    def generate_csv_report(self, records: list, filename: str = "dfs_sensitivity_report.csv"):
        """
        生成CSV测试报告
        
        Args:
            records: 测试数据记录列表
            filename: 报告文件名
        """
        if not records:
            print("没有测试数据可生成报告")
            return
            
        try:
            # 定义报告字段(基础字段+功率数据字段)
            base_fields = ['timestamp', 'power_level', 'passed', 'sensitivity', 'power_diff']
            power_fields = [
                'Power[-92]',
                'Power[-92,-89]',
                'Power[-89,-86]',
                'Power[-86,-83]',
                'Power[-83,-80]',
                'Power[-80,-75]', 
                'Power[-75,-70]',
                'Power[-70,-65]', 
                'Power[-65,-60]', 
                'Power[-60,-55]', 
                'Power[-55,-50]',
                'Power[-50]'
            ]
            fieldnames = base_fields + power_fields
            
            with open(filename, 'w', newline='') as csvfile:
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                
                writer.writeheader()
                for record in records:
                    # 确保兼容旧格式记录
                    if 'sensitivity' not in record:
                        record['sensitivity'] = record.get('stats_value', 'N/A')
                        record['power_diff'] = 'N/A'
                    
                    # 确保功率数据字段存在
                    for field in power_fields:
                        if field not in record:
                            record[field] = 'N/A'
                    
                    writer.writerow(record)
                    
            print(f"测试报告已生成: {filename}")
            print(f"包含字段: {', '.join(fieldnames)}")
        except Exception as e:
            print(f"生成测试报告失败: {str(e)}")

    def cleanup(self):
        """清理资源"""
        if self.ssh_client:
            self.ssh_client.close()
        if self.instrument:
            self.instrument.close()
        if self.visa_rm:
            self.visa_rm.close()

def main():
    # 测试参数配置
    DEVICE_IP = "192.168.1.1"  # 需要修改为实际设备IP
    DEVICE_USERNAME = "root"   # 需要修改为实际用户名
    DEVICE_PASSWORD = "adminadminadmina"   # 需要修改为实际密码
    VISA_ADDRESS = "TCPIP0::192.168.100.254::hislip0::INSTR"  # 需要修改为实际仪器地址
    
    # 测试配置
    START_POWER = -50.0  # 起始功率（dBm）
    END_POWER = -90.0    # 结束功率（dBm）
    POWER_STEP = 1.0     # 功率步进（dB）
    TEST_DURATION = 1.0  # 每个功率等级的测试时间（秒）

    # 创建测试实例
    tester = DFSSensitivityTest(
        device_ip=DEVICE_IP,
        device_username=DEVICE_USERNAME,
        device_password=DEVICE_PASSWORD,
        visa_address=VISA_ADDRESS
    )

    # 运行测试
    last_pass_power, test_records = tester.run_sensitivity_test(
        start_power=START_POWER,
        end_power=END_POWER,
        step=POWER_STEP,
        test_duration=TEST_DURATION
    )

    if test_records:  # 只要有测试数据就生成报告
        report_filename = f"dfs_sensitivity_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        try:
            tester.generate_csv_report(test_records, report_filename)
            print(f"测试报告已生成: {report_filename}")
        except Exception as e:
            print(f"生成报告失败: {str(e)}")

if __name__ == "__main__":
    main()