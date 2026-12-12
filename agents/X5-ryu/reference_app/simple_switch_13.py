# simple_switch_13.py — Aplicación de referencia del plan v1 (Ryu, OpenFlow 1.3).
#
# Paridad obligatoria (plan v1, tabla «Aplicación de referencia»): la MISMA lógica existe en
# osken_app/simple_switch_13.py con los imports cambiados (osken en vez de ryu). Cualquier cambio
# aquí debe replicarse allí y viceversa; la paridad la revisa R3 (plan v2, X5-C).
# LOC de esta app se cuenta con cloc para la dimensión G (X5-RY/X5-OK → loc.csv).
"""OpenFlow 1.3 learning switch de referencia (Ryu 4.34, hub eventlet)."""
from ryu.base import app_manager
from ryu.controller import ofp_event
from ryu.controller.handler import CONFIG_DISPATCHER, MAIN_DISPATCHER, set_ev_cls
from ryu.ofproto import ofproto_v1_3


class SimpleSwitch13(app_manager.RyuApp):
    OFP_VERSIONS = [ofproto_v1_3.OFP_VERSION]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.mac_to_port = {}          # {dpid: {mac: puerto}} — aprendizaje MAC del plan v1

    @set_ev_cls(ofp_event.EventOFPSwitchFeatures, CONFIG_DISPATCHER)
    def switch_features_handler(self, ev):
        """Regla table-miss (prioridad 0) que envía PACKET_IN — pipeline reactivo estándar OF1.3."""
        dp = ev.msg.datapath
        ofp = dp.ofproto
        parser = dp.ofproto_parser
        match = parser.OFPMatch()
        actions = [parser.OFPActionOutput(ofp.OFPP_CONTROLLER, ofp.OFPCML_NO_BUFFER)]
        self._add_flow(dp, 0, match, actions)

    def _add_flow(self, dp, priority, match, actions):
        ofp = dp.ofproto
        parser = dp.ofproto_parser
        inst = [parser.OFPInstructionActions(ofp.OFPIT_APPLY_ACTIONS, actions)]
        mod = parser.OFPFlowMod(datapath=dp, priority=priority, match=match, instructions=inst)
        dp.send_msg(mod)

    @set_ev_cls(ofp_event.EventOFPPacketIn, MAIN_DISPATCHER)
    def packet_in_handler(self, ev):
        msg = ev.msg
        dp = msg.datapath
        ofp = dp.ofproto
        parser = dp.ofproto_parser
        in_port = msg.match["in_port"]

        pkt = packet.Packet(msg.data)
        eth = pkt.get_protocols(ethernet.ethernet)[0]
        if eth.ethertype == ether_types.ETH_TYPE_LLDP:
            return                                    # ignorar LLDP (descubrimiento de Mininet)

        dst = eth.dst
        src = eth.src
        dpid = dp.id
        self.mac_to_port.setdefault(dpid, {})
        self.mac_to_port[dpid][src] = in_port         # aprender la MAC de origen

        out_port = self.mac_to_port[dpid].get(dst, ofp.OFPP_FLOOD)
        actions = [parser.OFPActionOutput(out_port)]

        if out_port != ofp.OFPP_FLOOD:                # instalar flujo cuando el destino es conocido
            match = parser.OFPMatch(in_port=in_port, eth_dst=dst, eth_src=src)
            self._add_flow(dp, 1, match, actions)     # FLOW_MOD: el par de esta PACKET_IN por xid

        out = parser.OFPPacketOut(datapath=dp, buffer_id=ofp.OFP_NO_BUFFER,
                                  in_port=in_port, actions=actions, data=msg.data)
        dp.send_msg(out)


# Imports de procesamiento de paquetes (declarados al final para no ofuscar la lógica central)
# CORRECCIÓN X5-RY vs. el kit de M0 (diff documentado en evidence/app_diff_vs_kit.patch):
# en Ryu 4.34 las constantes viven en ryu.lib.packet.ether_types; el módulo
# ryu.lib.ether_types es de la API moderna y NO existe en el sdist 4.34
# (ImportError real registrado en la bitácora). La paridad con os-ken la revisa R3.
from ryu.lib.packet import ether_types                # noqa: E402
from ryu.lib.packet import ethernet, packet           # noqa: E402
