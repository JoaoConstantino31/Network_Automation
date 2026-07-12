from napalm import get_network_driver
from jinja2 import Environment, FileSystemLoader
import os
from concurrent.futures import ThreadPoolExecutor, as_completed
from tabulate import tabulate

# Lista de routers com parâmetros de configuração
ROUTERS = [
    {
        'hostname': 'clab-aar-lab-r1',
        'ether1_ip': '172.16.12.1',
        'ether1_mask': '255.255.255.0',
        'ether2_ip': '192.168.1.254',
        'ether2_mask': '255.255.255.0',
        'ether3_ip': '172.16.13.1',
        'ether3_mask': '255.255.255.0',
        'ether4_ip': '172.16.14.1',
        'ether4_mask': '255.255.255.0',
        'loopback_ip': '172.16.0.1',
        'loopback_mask': '255.255.255.255',
        'ospf_area_1': '0',
        'ospf_area_2': '1'
    },
    {
        'hostname': 'clab-aar-lab-r2',
        'ether1_ip': '172.16.12.2',
        'ether1_mask': '255.255.255.0',
        'ether2_ip': '192.168.2.254',
        'ether2_mask': '255.255.255.0',
        'ether3_ip': '172.16.23.2',
        'ether3_mask': '255.255.255.0',
        'ether4_ip': '172.16.24.2',
        'ether4_mask': '255.255.255.0',
        'loopback_ip': '172.16.0.2',
        'loopback_mask': '255.255.255.255',
        'ospf_area_1': '0',
        'ospf_area_2': '2'
    }
]

# Gera configuração a partir do template
def generate_config(router_params):
    env = Environment(loader=FileSystemLoader(os.path.expanduser("~/clab-aar-lab/templates")))
    template = env.get_template("arista_config.j2")
    return template.render(
        hostname=router_params['hostname'],
        router_params=router_params,
        loopback_ip=router_params['loopback_ip'],
        loopback_mask=router_params['loopback_mask'],
        ospf_area_1=router_params['ospf_area_1'],
        ospf_area_2=router_params['ospf_area_2']
    )

# Aplica configuração ao router
def apply_config(router):
    try:
        driver = get_network_driver('eos')
        optional_args = {"transport": "https"}
        device = driver(router['hostname'], 'admin', 'admin', optional_args=optional_args)
        device.open()

        config = generate_config(router)
        device.load_merge_candidate(config=config)
        print(f"\n[+] Configuração gerada para {router['hostname']}:\n{config}")
        diff = device.compare_config()
        if diff:
            print(f"[~] Diferenças detectadas em {router['hostname']}:\n{diff}")
            device.commit_config()
            print(f"[✓] Config aplicado: {router['hostname']}")
        else:
            print(f"[=] Sem alterações necessárias em {router['hostname']}")
            device.discard_config()

        device.close()
        return (router['hostname'], True)
    except Exception as e:
        print(f"[X] Erro em {router['hostname']}: {e}")
        return (router['hostname'], False)

def test_connectivity(router, destinos):
    resultados = []
    try:
        driver = get_network_driver('eos')
        optional_args = {"transport": "https"}
        device = driver(router['hostname'], 'admin', 'admin', optional_args=optional_args)
        device.open()   

        for destino in destinos:
            try:
                ping_result = device.ping(destino)
                success = ping_result.get('success', {})
                packet_loss = success.get('packet_loss', 100)
                probes_sent = success.get('probes_sent', 0)
                success_pct = ((probes_sent - packet_loss) / probes_sent * 100) if probes_sent > 0 else 0

                if packet_loss == 100:
                    resultados.append((router['hostname'], destino, 'Falhou (100% loss)'))
                elif success_pct > 0:
                    resultados.append((router['hostname'], destino, f'OK ({success_pct:.0f}% success)'))
                else:
                    resultados.append((router['hostname'], destino, 'Falhou (0% success)'))
            except Exception as e:
                print(f"[!] Erro ao pingar {destino} de {router['hostname']}: {e}")
                resultados.append((router['hostname'], destino, f"Erro: {str(e)[:50]}..."))

        device.close()
    except Exception as e:
        print(f"[X] Erro ao testar conectividade em {router['hostname']}: {e}")
        for destino in destinos:
            resultados.append((router['hostname'], destino, f"Erro dispositivo: {str(e)[:50]}..."))
    return resultados
    

def main():
    # Etapa 1: Aplicar configuração
    with ThreadPoolExecutor() as executor:
        futures = {executor.submit(apply_config, router): router for router in ROUTERS}
        configs_applied = {}
        for future in as_completed(futures):
            hostname, success = future.result()
            configs_applied[hostname] = success
    
    # Etapa 2: Testar conectividade
    destinos_ping = [
        "172.16.0.1",
        "172.16.0.2",
        "172.16.0.3",
        "172.16.0.4",
        "172.16.13.1",
        "172.16.13.3",
        "172.16.23.2",
        "172.16.24.2",
        "172.16.24.4",
        "172.16.12.1",
        "172.16.12.2",  
        "192.168.3.254",
        "172.16.14.1",
        "172.16.14.4"
    ]
        
    resultados_ping = []
    with ThreadPoolExecutor() as executor:
        futures = []
        for router in ROUTERS:
            if configs_applied.get(router['hostname']):
                futures.append(executor.submit(test_connectivity, router, destinos_ping))

        for future in as_completed(futures):
            resultados_ping.extend(future.result())

    # Etapa 3: Mostrar tabela
    print("\nResultados dos testes de conectividade:")
    print(tabulate(resultados_ping, 
                  headers=["Router", "Destino", "Status"], 
                  tablefmt="fancy_grid"))

if __name__ == "__main__":
    main()
