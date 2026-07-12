import csv
import json
import datetime
from netmiko import ConnectHandler

def read_csv(filename):
    with open(filename, newline='') as csvfile:
        reader = csv.DictReader(csvfile)
        return [row for row in reader]

def parse_arista_version(output):
    data = json.loads(output)
    return data.get('version', '')

def parse_nokia_version(output):
    for line in output.split('\n'):
        if 'software version' in line.lower():
            parts = line.split(':')
            if len(parts) > 1:
                return parts[1].strip()
    return ''

def parse_mikrotik_version(output):
    for line in output.split('\n'):
        if 'version:' in line:
            return line.split(':')[1].strip()
    return ''

def get_router_data(device):
    try:
        # Configurações específicas para Nokia SRL
        if device['device_type'] == 'nokia_srl':
            device['global_delay_factor'] = 2  # Aumenta o tempo de espera
            device['session_log'] = 'nokia_session.log'  # Para debug

        with ConnectHandler(**device) as conn:

            # Entrar no modo privilegiado se necessário (para Arista)
            if device['device_type'] == 'arista_eos':
                conn.enable()
                
            # 1. Obter a versão do software
            version_parser = {
                'arista_eos': ('show version | json', parse_arista_version),
                'nokia_srl': ('show version', parse_nokia_version),
                'mikrotik_routeros': ('/system resource print', parse_mikrotik_version)
            }.get(device['device_type'], ('', lambda x: ''))
            
            version_output = conn.send_command(version_parser[0])
            sw_version = version_parser[1](version_output)
            
            # 2. Obter vizinhança LLDP
            lldp_cmd = {
                'arista_eos': 'show lldp neighbors detail | json',
                'nokia_srl': 'show system lldp neighbor',
                'mikrotik_routeros': '/ip neighbor print'
            }.get(device['device_type'], '')
            
            lldp_neighbors = conn.send_command(lldp_cmd) if lldp_cmd else ''
            
            # 3. Obter lista de interfaces e IPs
            interfaces_cmd = {
                'arista_eos': 'show interfaces | json',
                'nokia_srl': 'show interface',
                'mikrotik_routeros': '/interface print detail'
            }.get(device['device_type'], '')
            
            interfaces = conn.send_command(interfaces_cmd) if interfaces_cmd else ''
            
            # 4. Obter configuração ativa
            config_cmd = {
                'arista_eos': 'show running-config',
                'nokia_srl': 'info from running /',
                'mikrotik_routeros': '/export'
            }.get(device['device_type'], '')
            
            config = conn.send_command(config_cmd) if config_cmd else ''
    
        return sw_version, lldp_neighbors, interfaces, config
    
    except Exception as e:
        print(f"Erro ao conectar a {device['host']}: {e}")
        # Log de erro para nokia SRL 
        if device['device_type'] == 'nokia_srl':
            print("Dica para Nokia SRL: Verifique se o dispositivo está respondendo e se os comandos são compatíveis.")
        return None, None, None, None

def save_output(router, sw_version, lldp_neighbors, interfaces, config):
    timestamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
    
    # Salvar versão
    with open(f'versions_{timestamp}.txt', 'a') as f:
        f.write(f"{router['host']},{sw_version}\n")
    
    # Salvar vizinhança LLDP 
    with open(f'neighbours_{router["host"]}_{timestamp}.txt', 'w') as f:
        f.write("interface,neighbour_hostname,neighbour_interface\n")
        f.write(lldp_neighbors)  
    
    # Salvar interfaces 
    with open(f'interfaces_{router["host"]}_{timestamp}.txt', 'w') as f:
        f.write("interface,status,ip,mask\n")
        f.write(interfaces) 
    
    # Salvar configuração
    with open(f'conf_{router["host"]}_{timestamp}.txt', 'w') as f:
        f.write(config)

def main():
    logins = read_csv('login.csv')
    
    devices = []
    for row in logins:
        device = {
            'host': row['host'],
            'port': int(row['port']),
            'username': row['user'],
            'password': row['password'],
            'secret': row['enable_password'],
            'device_type': row['type']
        }
        devices.append(device)
    
    for device in devices:
        sw_version, lldp_neighbors, interfaces, config = get_router_data(device)
        if sw_version is not None:
            save_output(device, sw_version, lldp_neighbors, interfaces, config)
    
if __name__ == '__main__':
    main()