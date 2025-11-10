from pysnmp.hlapi import * 
import json

# Comunidad SNMP y lista de IPs a escanear
community = 'B3lgr4n0-LAB'
ips = ['10.54.100.248', '10.54.100.249']  # Puedes automatizarlo más adelante

# OIDs comunes para CDP o LLDP
CDP_OID = '1.3.6.1.4.1.9.9.23.1.2.1.1.6'  # cdpCacheDeviceId (Cisco)
SYSNAME_OID = '1.3.6.1.2.1.1.5.0'

nodes = []
edges = []

def snmp_get(ip, oid):
    for (errorIndication, errorStatus, errorIndex, varBinds) in getCmd(
        SnmpEngine(),
        CommunityData(community),
        UdpTransportTarget((ip, 161)),
        ContextData(),
        ObjectType(ObjectIdentity(oid))
    ):
        if errorIndication or errorStatus:
            return None
        for varBind in varBinds:
            return str(varBind[1])

def snmp_walk(ip, oid_prefix):
    results = []
    for (errorIndication, errorStatus, errorIndex, varBinds) in nextCmd(
        SnmpEngine(),
        CommunityData(community),
        UdpTransportTarget((ip, 161)),
        ContextData(),
        ObjectType(ObjectIdentity(oid_prefix)),
        lexicographicMode=False
    ):
        if errorIndication or errorStatus:
            break
        for varBind in varBinds:
            oid, val = varBind
            results.append((str(oid), str(val)))
    return results

# Procesamos los nodos
for ip in ips:
    name = snmp_get(ip, SYSNAME_OID) or ip
    nodes.append({"data": {"id": ip, "label": name}})

    # Descubrir vecinos por CDP
    cdp_neighbors = snmp_walk(ip, CDP_OID)
    for oid, neighbor in cdp_neighbors:
        edges.append({"data": {"source": ip, "target": neighbor}})

# Exportar como JSON
with open("topology.json", "w") as f:
    json.dump({"nodes": nodes, "edges": edges}, f, indent=2)

