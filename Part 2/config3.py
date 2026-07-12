import serial
import time
import json
import serial.tools.list_ports
import paramiko
import time

def load_config(config_file='config.json'):
    """Load configuration from a JSON file."""
    with open(config_file, 'r') as file:
        return json.load(file)

def send_command(console, command, wait=2):
    """Send a command and return the output."""
    console.write(command.encode() + b'\n')
    time.sleep(wait)
    bytes_to_read = console.inWaiting()
    return console.read(bytes_to_read).decode() if bytes_to_read else ""

def detect_router_model(console):
    """Detect the router model by sending a show version command."""
    output = send_command(console, "show version")
    if "Cisco IOS Software, 1841" in output:
        return "Cisco 1800"
    elif "Cisco 4200" in output:
        return "Cisco 4200"
    elif "Cisco 2900" in output:
        return "Cisco 2900"
    elif "Cisco 3600" in output:
        return "Cisco 3600"
    elif "Cisco 7200" in output:
        return "Cisco 7200"
    elif "Cisco ISR 4000" in output:
        return "Cisco ISR 4000"
    elif "Cisco Catalyst 9000" in output:
        return "Cisco Catalyst 9000"
    else:
        print(f"[DEBUG] show version output:\n{output}")
        return "Unknown"
    
    
def get_router_interfaces(router_model):
    """Return interface names based on the router model."""
    interfaces = {
        "Cisco 1800": ("FastEthernet0/0", "FastEthernet0/1"),
        "Cisco 4200": ("GigabitEthernet0/0", "GigabitEthernet0/1"),
        "Cisco 2900": ("FastEthernet0/0", "Serial0/0/0"),
        "Cisco 3600": ("Ethernet0/0", "Serial1/0"),
        "Cisco 7200": ("GigabitEthernet1/0", "Serial2/0"),
        "Cisco ISR 4000": ("TenGigabitEthernet0/0/0", "GigabitEthernet0/0/0"),
        "Cisco Catalyst 9000": ("TwentyFiveGigE1/0/1", "FortyGigabitEthernet1/0/1")
    }
    return interfaces.get(router_model, (None, None))

def check_for_new_device(config):
    """Check if a new device is connected to the serial port."""
    try:
        with serial.Serial(port=config['serial']['port'], baudrate=config['serial']['baud_rate'], parity='N',
                           stopbits=1, bytesize=8, timeout=config['serial']['timeout']) as console:
            if console.isOpen():
                console.write(b"\n")  # Send a newline to check if the device responds
                time.sleep(2)
                if console.inWaiting() > 0:
                    return True
    except serial.SerialException:
        pass
    return False

def detect_existing_config(console, config, router_model):
    """Detect existing configurations and return the found configurations."""
    existing_config = {}

    # Get interface names based on router model
    interface_0, interface_1 = get_router_interfaces(router_model)
    if not interface_0 or not interface_1:
        print(f"[WARNING] Unknown router model: {router_model}. Cannot detect existing configuration.")
        return existing_config

    # Check IP configuration of the interfaces
    output = send_command(console, f"show running-config interface {interface_0}")
    if config['network']['internal_ip'] in output:
        existing_config[interface_0] = config['network']['internal_ip']

    output = send_command(console, f"show running-config interface {interface_1}")
    if config['network']['lab_network_ip'] in output:
        existing_config[interface_1] = config['network']['lab_network_ip']

    # Check Loopback interface configuration
    output = send_command(console, "show running-config interface Loopback0")
    if config['network']['loopback_ip'] in output:
        existing_config['Loopback0'] = config['network']['loopback_ip']

    # Check OSPF configuration
    output = send_command(console, "show running-config router ospf")
    if f"router-id {config['network']['loopback_ip']}" in output:
        existing_config['OSPF'] = config['network']['loopback_ip']

    return existing_config

def cleanup_previous_config(console, existing_config, router_model):
    """Remove old configurations if necessary."""
    # Get interface names based on router model
    interface_0, interface_1 = get_router_interfaces(router_model)
    if not interface_0 or not interface_1:
        print(f"[WARNING] Unknown router model: {router_model}. Cannot clean up previous configuration.")
        return

    # Remove configurations for the interfaces
    if interface_0 in existing_config:
        print(f"[INFO] Removing configuration {existing_config[interface_0]} on interface {interface_0}")
        send_command(console, "conf t")
        send_command(console, f"no interface {interface_0}")
        send_command(console, "exit")

    if interface_1 in existing_config:
        print(f"[INFO] Removing configuration {existing_config[interface_1]} on interface {interface_1}")
        send_command(console, "conf t")
        send_command(console, f"no interface {interface_1}")
        send_command(console, "exit")

    # Remove Loopback configuration
    if 'Loopback0' in existing_config:
        print(f"[INFO] Removing configuration of {existing_config['Loopback0']} on interface Loopback0")
        send_command(console, "conf t")
        send_command(console, "no interface Loopback0")
        send_command(console, "exit")

    # Remove OSPF configuration
    if 'OSPF' in existing_config:
        print(f"[INFO] Removing OSPF configuration with router-id {existing_config['OSPF']}")
        send_command(console, "conf t")
        send_command(console, "no router ospf 1")
        send_command(console, "exit")

def apply_configuration(console, config, router_model):
    """Apply IP configuration on interfaces based on the router model."""
    if router_model == "Cisco 1800":
        print("[INFO] Applying IP configuration for Cisco 1800 router.")
        commands = config['commands_cisco_1800']
    elif router_model == "Cisco 4200":
        print("[INFO] Applying IP configuration for Cisco 4200 router.")
        commands = config['commands_cisco_4200']
    elif router_model == "Cisco 2900":
        print("[INFO] Applying IP configuration for Cisco 2900 router.")
        commands = config['commands_cisco_2900']
    elif router_model == "Cisco 3600":
        print("[INFO] Applying IP configuration for Cisco 3600 router.")
        commands = config['commands_cisco_3600']
    elif router_model == "Cisco 7200":
        print("[INFO] Applying IP configuration for Cisco 7200 router.")
        commands = config['commands_cisco_7200']
    elif router_model == "Cisco ISR 4000":
        print("[INFO] Applying IP configuration for Cisco ISR 4000 router.")
        commands = config['commands_cisco_isr_4000']
    elif router_model == "Cisco Catalyst 9000":
        print("[INFO] Applying IP configuration for Cisco Catalyst 9000 router.")
        commands = config['commands_cisco_catalyst_9000']
    else:
        print("[WARNING] Unknown router model. Applying default configuration.")
        commands = config['commands']

    for cmd in commands:
        formatted_cmd = cmd.format(
            internal_ip=config['network']['internal_ip'],
            lab_network_ip=config['network']['lab_network_ip'],
            subnet_mask=config['network']['subnet_mask']
        )
        response = send_command(console, formatted_cmd)
        print(response)

def enable_telnet_access(console, config) -> bool:
    """Configura o router para aceitar conexões Telnet."""
    try:
        print("[INFO] Configurando acesso Telnet no router...")
        
        telnet_commands = [
            "configure terminal",
            "username admin privilege 15 secret " + config['telnet']['password'],
            "line vty 0 4",
            "transport input telnet",
            "login local",
            "exit",
            "enable secret " + config['telnet']['password'],
            "end",
            "write memory"
        ]
        
        for cmd in telnet_commands:
            output = send_command(console, cmd)
            print(output)
            
        print("[SUCESSO] Acesso Telnet configurado com sucesso!")
        return True
        
    except Exception as e:
        print(f"[ERRO] Falha ao configurar Telnet: {e}")
        return False
    
def configure_via_telnet(console, config):
    """Configure OSPF and Loopback via Telnet using Paramiko."""
    print(f"[INFO] Attempting Telnet connection to {config['telnet']['host']}:{config['telnet']['telnet_port']}")
        
    print("[INFO] Telnet connection established, starting configuration...")

    # Apply Telnet-specific commands (OSPF and Loopback)
    for cmd in config['telnet']['commands']:
            formatted_cmd = cmd.format(
                internal_ip=config['network']['internal_ip'],
                lab_network_ip=config['network']['lab_network_ip'],
                loopback_ip=config['network']['loopback_ip'],
                subnet_mask=config['network']['subnet_mask'],
                ospf_area=config['network']['ospf_area']
            )
            output = send_command(console, cmd)
            print(output)
        
    print("[SUCCESS] Telnet configuration completed!")
    return True

def main():
    config = load_config()

    while True:
        if check_for_new_device(config):
            print("[INFO] New device detected!")
            try:
                with serial.Serial(port=config['serial']['port'], baudrate=config['serial']['baud_rate'], parity='N',
                                   stopbits=1, bytesize=8, timeout=config['serial']['timeout']) as console:

                    if console.isOpen():
                        print("[INFO] Serial Connection Established!")

                        # Detect router model
                        router_model = detect_router_model(console)
                        print(f"[INFO] Detected router model: {router_model}")

                        # Display initial interface information
                        time.sleep(1)
                        output = send_command(console, "sshow ip interface brief")
                        print(output)

                        # Check existing configurations and clean up if necessary
                        existing_config = detect_existing_config(console, config, router_model)
                        if existing_config:
                            print("[INFO] Existing configurations detected.")
                            cleanup_previous_config(console, existing_config, router_model)

                        # Apply configuration based on router model (interfaces)
                        apply_configuration(console, config, router_model)
                        time.sleep(5)

                        # Configure OSPF e Loopback via Telnet
                        enable_telnet_access(console, config)
                        time.sleep(5)
                        configure_via_telnet(console, config)
                        time.sleep(5)
                        print("[SUCCESS] Configuration completed!")

                        output = send_command(console, "show running-config | include ospf")
                        print(output)
                        break  # Exit the loop after configuring the device

            except serial.SerialException as e:
                print(f"[ERROR] Serial communication error: {e}")
        else:
            print("[INFO] No new device detected. Waiting...")
            time.sleep(10)  # Wait for 10 seconds before checking again

if __name__ == "__main__":
    main()