import re
import base64
import json
from urllib.parse import urlparse, parse_qs, urlunparse, urlencode
import ipaddress


def is_valid_ipv4(ip_str: str) -> bool:
    """Validate if a string is a valid IPv4 address without port."""
    # Reject if contains colon (likely has port)
    if ':' in ip_str:
        return False
    try:
        ipaddress.IPv4Address(ip_str)
        return True
    except ipaddress.AddressValueError:
        return False


def validate_config(config_line: str) -> bool:
    """Validate if config line starts with a supported protocol prefix."""
    supported_prefixes = ['vmess://', 'vless://', 'wireguard://', 'trojan://']
    return any(config_line.strip().startswith(prefix) for prefix in supported_prefixes)


def get_config_type(config_line: str) -> str:
    """Get the type of config from its prefix."""
    config_line = config_line.strip()
    if config_line.startswith('vmess://'):
        return 'vmess'
    elif config_line.startswith('vless://'):
        return 'vless'
    elif config_line.startswith('wireguard://'):
        return 'wireguard'
    elif config_line.startswith('trojan://'):
        return 'trojan'
    return 'unknown'


def replace_ip_in_uri_config(config_line: str, new_ip: str) -> str:
    """Replace IP in URI-based configs (VLESS, WireGuard, Trojan).
    
    Format: protocol://credentials@ip:port?params#name
    """
    config_line = config_line.strip()
    
    # Find the protocol prefix
    protocol_end = config_line.find('://')
    if protocol_end == -1:
        return config_line
    
    protocol = config_line[:protocol_end + 3]
    rest = config_line[protocol_end + 3:]
    
    # Find credentials@ part
    at_index = rest.find('@')
    if at_index == -1:
        return config_line
    
    credentials = rest[:at_index]
    after_at = rest[at_index + 1:]
    
    # Find ip:port part
    colon_index = after_at.find(':')
    if colon_index == -1:
        return config_line
    
    # Find the end of port (could be followed by ? or # or end of string)
    port_end = len(after_at)
    for i in range(colon_index + 1, len(after_at)):
        if after_at[i] in ['?', '#']:
            port_end = i
            break
    
    old_port = after_at[colon_index + 1:port_end]
    remaining = after_at[port_end:]
    
    # Construct new URI
    return f"{protocol}{credentials}@{new_ip}:{old_port}{remaining}"


def replace_ip_in_vmess_config(config_line: str, new_ip: str) -> str:
    """Replace IP in VMESS config (base64 encoded JSON).
    
    Format: vmess://base64encodedjson
    """
    config_line = config_line.strip()
    
    # Extract the base64 part
    base64_part = config_line[8:]  # Remove 'vmess://'
    
    try:
        # Decode base64
        decoded = base64.b64decode(base64_part).decode('utf-8')
        config_json = json.loads(decoded)
        
        # Replace the 'add' field (which contains the address/IP)
        if 'add' in config_json:
            config_json['add'] = new_ip
        
        # Re-encode to base64
        new_json = json.dumps(config_json, separators=(',', ':'))
        new_base64 = base64.b64encode(new_json.encode('utf-8')).decode('utf-8')
        
        return f"vmess://{new_base64}"
    except Exception:
        # If parsing fails, return original
        return config_line


def replace_ip_in_config(config_line: str, new_ip: str) -> str:
    """Replace IP in any supported config type."""
    config_type = get_config_type(config_line)
    
    if config_type == 'vmess':
        return replace_ip_in_vmess_config(config_line, new_ip)
    elif config_type in ['vless', 'wireguard', 'trojan']:
        return replace_ip_in_uri_config(config_line, new_ip)
    else:
        return config_line


def generate_configs_cross_product(configs: list, ips: list) -> list:
    """Generate cross-product of configs × IPs.
    
    Each config is duplicated for each IP with the IP replaced.
    """
    result = []
    for config in configs:
        for ip in ips:
            modified_config = replace_ip_in_config(config.strip(), ip)
            result.append(modified_config)
    return result


def parse_input_lines(text: str) -> list:
    """Parse input text into list of non-empty lines."""
    return [line.strip() for line in text.strip().split('\n') if line.strip()]
