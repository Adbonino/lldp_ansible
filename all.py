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
        print('IMPTIMIENTO ITERAICON DE SNMP_WALK')
        print(varBind)

        oid, val = varBind
        oid_parts = oid.prettyPrint().split('.')

        atributo = int(oid_parts[-4])  # atributo LLDP
        vecino_id = oid_parts[-2]      # índice del vecino

        if vecino_id not in vecinos:
            vecinos[vecino_id] = {}

        vecinos[vecino_id][atributo] = val.prettyPrint()

    print("=== Vecinos LLDP ===")
    for vecino_id, datos in vecinos.items():
        print(f"Vecino {vecino_id}:")
        print(f"  Chassis ID: {datos.get(5, 'N/A')}")
        print(f"  Puerto local: {datos.get(7, 'N/A')}")
        print(f"  Puerto remoto: {datos.get(8, 'N/A').replace('#','').strip()}")
        print(f"  Nombre sistema: {datos.get(9, 'N/A')}")
        print(f"  Descripción sistema: {datos.get(10, 'N/A')}")
        print()



if __name__ == "__main__":
    comunidad = 'B3lgr4n0-LAB$'
    ip_dispositivo = '10.54.100.248'
    obtener_vecinos_lldp(comunidad, ip_dispositivo)

