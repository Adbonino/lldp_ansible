from pysnmp.hlapi import *

def snmp_walk(community, ip, oid):
    for (errorIndication,
         errorStatus,
         errorIndex,
         varBinds) in nextCmd(
            SnmpEngine(),
            CommunityData(community, mpModel=1),
            UdpTransportTarget((ip, 161)),
            ContextData(),
            ObjectType(ObjectIdentity(oid)),
            lexicographicMode=False):

        if errorIndication:
            print(f"Error: {errorIndication}")
            return
        elif errorStatus:
            print(f'Error: {errorStatus.prettyPrint()} at {errorIndex}')
            return
        else:
            for varBind in varBinds:
                yield varBind

def obtener_vecinos_lldp(community, ip):
    base_oid = '1.0.8802.1.1.2.1.4.1.1'
    vecinos = {}

    for varBind in snmp_walk(community, ip, base_oid):
        oid_str, val = str(varBind).split(' = ')
        oid_parts = oid_str.split('.')
        atributo = oid_parts[11]  # atributo LLDP
        index = oid_parts[12]     # índice del vecino

        if index not in vecinos:
            vecinos[index] = {}

        if atributo == '7':
            vecinos[index]['port_id'] = val
        elif atributo == '9':
            vecinos[index]['system_name'] = val

    if vecinos:
        print("=== Vecinos LLDP ===")
        for idx, info in vecinos.items():
            port = info.get('port_id', 'Desconocido')
            name = info.get('system_name', 'Desconocido')
            print(f"Vecino {idx}: Sistema: {name}, Puerto remoto: {port}")
    else:
        print("No se encontraron vecinos LLDP.")

if __name__ == "__main__":
    comunidad = 'B3lgr4n0-LAB$'
    ip_dispositivo = '10.54.100.248'  # Cambia por la IP real
    obtener_vecinos_lldp(comunidad, ip_dispositivo)

