/ip/address/add interface=lo address=172.16.0.4/32
/ip/address/add interface=ether4 address=172.16.14.4/24
/ip/address/add interface=ether3 address=172.16.24.4/24
/ip/address/add interface=ether2 address=192.168.4.254/24
/ip/address/add interface=ether5 address=192.168.14.4/24

/routing/ospf/instance/add name=default-instance router-id=172.16.0.4 disabled=no

/routing/ospf/area/add name=backbone area-id=0.0.0.0 instance=default-instance
/routing/ospf/area/add name=area4 area-id=0.0.0.4 instance=default-instance

/routing ospf interface-template remove [find]
/routing/ospf/interface-template/add area=backbone disabled=no interfaces=ether4 networks=172.16.14.0/24 type=ptp
/routing/ospf/interface-template/add area=backbone disabled=no interfaces=ether3 networks=172.16.24.0/24 type=ptp
/routing/ospf/interface-template/add area=area4 disabled=no interfaces=ether2 networks=192.168.4.0/24 type=ptp
/routing/ospf/interface-template/add area=backbone disabled=no interfaces=lo networks=172.16.0.4/32 passive type=ptp
/routing/ospf/interface-template/add area=area4 disabled=no interfaces=ether5 networks=192.168.14.0/24 type=ptp

/system/ntp/client/set enabled=yes servers=193.136.152.72

