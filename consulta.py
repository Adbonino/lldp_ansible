from pysnmp.hlapi import (
        SnmpEngine,
        CommunityData,
        UdpTransportTarget,
        ContextData,
        ObjectType,
        ObjectIdentity,
        getCmd,
        nextCmd
        )

def snmp_get(community, ip, oid):
  iterator = getCmd(
    SnmpEngine(),
    CommunityData(community, mpModel=1),  # mpModel=1 para SNMPv2c
    UdpTransportTarget((ip, 161)),
    ContextData(),
    ObjectType(ObjectIdentity(oid))
  )

  errorIndication, errorStatus, errorIndex, varBinds = next(iterator)

  if errorIndication:
    print(f"Error: {errorIndication}")
    return None
  elif errorStatus:
    print(f'Error: {errorStatus.prettyPrint()} at {errorIndex}')
    return None
  else:
    for varBind in varBinds:
      return varBind.prettyPrint().split('=')[1].strip()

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
          break
        elif errorStatus:
          print(f'Error: {errorStatus.prettyPrint()} at {errorIndex}')
          break
        else:
          for varBind in varBinds:
            print(varBind.prettyPrint())

def obtener_vecinos_lldp(community, ip):
  # OIDs LLDP que nos interesan
  base_oid = '1.0.8802.1.1.2.1.4.1.1'
  # Estos sufijos son:
  # 5: chassis id (no usado aquí)
  # 7: port id
  # 9: system name
  vecinos = {}
  for varBind in snmp_walk(community, ip, base_oid):
    oid_str, val = str(varBind).split(' = ')
    # El OID tiene esta forma:
    # 1.0.8802.1.1.2.1.4.1.1.<atributo>.<index>
    # Ejemplo: 1.0.8802.1.1.2.1.4.1.1.7.1
    oid_parts = oid_str.split('.')
    atributo = oid_parts[11]  # El atributo está en esa posición
    index = oid_parts[12]     # índice del vecino
    if index not in vecinos:
      vecinos[index] = {}
    if atributo == '7':
      vecinos[index]['port_id'] = val
    elif atributo == '9':
      vecinos[index]['system_name'] = val
  # Mostrar vecinos encontrados
  print("\n=== Vecinos LLDP ===")
  for idx, info in vecinos.items():
    port = info.get('port_id', 'Desconocido')
    name = info.get('system_name', 'Desconocido')
    print(f"Vecino {idx}: Sistema: {name}, Puerto remoto: {port}")


def main():
  ip_dispositivo = '10.54.100.248'
  comunidad = 'B3lgr4n0-LAB$'
  print("=== Nombre del sistema ===")
  sys_name = snmp_get(comunidad, ip_dispositivo, '1.3.6.1.2.1.1.5.0')  # sysName.0
  if sys_name:
    print(sys_name)
  print("\n=== Interfaces ===")
  snmp_walk(comunidad, ip_dispositivo, '1.3.6.1.2.1.2.2.1.2')  # ifDesc

  obtener_vecinos_lldp(comunidad, ip_dispositivo)


if __name__ == "__main__":
  main()
