from napalm import get_network_driver
from jinja2 import Environment, FileSystemLoader
from tabulate import tabulate
import os

# Dados do router
ROUTER_NAME = "clab-aar-lab-r3"
HOSTNAME = "srlinux-r3"

# Interfaces e endereços IP
interfaces = {
    "lo0": "172.16.0.3/32",
    "ethernet-1/1": "172.16.13.3/24",
    "ethernet-1/2": "172.16.23.3/24",
    "ethernet-1/3": "192.168.3.254/24"
}

# Áreas OSPF por interface
ospf_areas = {
    "ethernet-1/1": "0.0.0.0",
    "ethernet-1/2": "0.0.0.0",
    "lo0": "0.0.0.0",
    "ethernet-1/3": "0.0.0.3"
}

# IP do loopback
loopback_ip = "172.16.0.3"

# Carrega o template Jinja2
env = Environment(loader=FileSystemLoader(os.path.expanduser("~/clab-aar-lab/templates")))
template = env.get_template("srl_config.j2")

# Renderiza o template com as variáveis
config = template.render(interfaces=interfaces, ospf_areas=ospf_areas, loopback_ip=loopback_ip)

# Inicializa o driver
driver = get_network_driver("srl")
optional_args = {
    "gnmi_port": 57400,
    "jsonrpc_port": 443,
    "target_name": ROUTER_NAME,
    "tls_ca": "./clab-aar-lab/r3/config/tls/clab-profile.pem",
    "skip_verify": True,
    "encoding": "JSON_IETF",
    "insecure": True
}

device = driver(ROUTER_NAME, "admin", "admin", 60, optional_args)

print(f" Ligando ao router {ROUTER_NAME}...")

try:
    device.open()
    print(" Conectado com sucesso.")
    print(" Configuração gerada:")
    print(config)

    device.load_merge_candidate(config=config)

    diffs = device.compare_config()
    if diffs:
        print(" Diferenças encontradas:")
        print(diffs)
        device.commit_config()
        print(" Configuração aplicada com sucesso.")
    else:
        print(" Nenhuma alteração necessária.")
        device.discard_config()

    # --- Testar conectividade com NAPALM ping ---
    destinos_ping = [
        "172.16.0.1", "172.16.0.2", "172.16.0.3", "172.16.0.4",
        "172.16.13.1", "172.16.13.3", "172.16.23.2", "172.16.24.2",
        "172.16.24.4", "172.16.12.1", "172.16.12.2", "192.168.3.254",
        "172.16.14.1", "172.16.14.4"
    ]

    resultados_ping = []

    for destino in destinos_ping:
        try:
            command = f"ping {destino} -c 3 network-instance default"
            output = device.cli([command])

            # Extrai o texto, independentemente da estrutura
            if isinstance(output, dict):
                if command in output and isinstance(output[command], dict):
                    resposta = output[command].get("text", "")
                elif "text" in output:
                    resposta = output["text"]
                else:
                    resposta = str(output)
            else:
                resposta = str(output)

            # print(f"[DEBUG] Resposta para {destino}:\n{resposta}")

            # Verifica pacotes recebidos
            if "bytes from" in resposta:
                received = resposta.count("bytes from")
                success_pct = (received / 3) * 100  
                resultados_ping.append((ROUTER_NAME, destino, f" OK ({success_pct:.0f}% sucesso)"))
            else:
                resultados_ping.append((ROUTER_NAME, destino, " Falhou (0% success)"))

        except Exception as e:
            print(f"[!] Erro ao pingar {destino} de {ROUTER_NAME}: {e}")
            resultados_ping.append((ROUTER_NAME, destino, f"Erro: {str(e)[:50]}...")) # Fecha conexão
    device.close()

    # Tabela de resultados
    print("\n Resultados dos testes de conectividade:")
    print(tabulate(resultados_ping, headers=["Router", "Destino", "Status"], tablefmt="fancy_grid"))
except Exception as e:
    print(f" Erro ao configurar o router: {e}")
    import traceback
    traceback.print_exc()
