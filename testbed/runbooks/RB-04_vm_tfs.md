# RB-04 · VM de TeraFlowSDN v8.0.0 (X3, tarea 5 · caso especial, en paralelo)

**Objetivo:** VM aparte con los requisitos de la guía oficial de TFS (plan v1: MicroK8s v1.29.15,
4 núcleos, 8 GB RAM; **confirmar contra la documentación vigente** — versions.lock.yaml marca
Python como NO_VERIFICADO por ser microservicios heterogéneos).

## 1. Crear la VM

```bash
# Ubuntu 22.04 LTS (o 24.04.5 si la guía v8 lo exige — verificar), 4 vCPU, 8 GB RAM, 40 GB disco
multipass launch --name tfs-vm --cpus 4 --memory 8G --disk 40G 22.04   # o el hipervisor disponible
```

## 2. Instalar MicroK8s y desplegar el tag congelado

```bash
multipass exec tfs-vm -- bash -c "
sudo snap install microk8s --classic --revision=1.29/stable && \
sudo microk8s status --wait-ready && \
sudo microk8s enable dns storage helm3 metallb:10.152.183.0/24 && \
git clone https://labs.etsi.org/rep/tfs/controller.git && \
cd controller && git checkout v8.0.0 && \
sudo microk8s.helm3 install tfs ./charts/ --values charts/tfs.values.yaml"
```

- **El tag congelado es `v8.0.0` (commit `05ecc5eb…`, 2026-11-11)**; NUNCA deploy de `master`.
- Verificar dentro de la VM que el driver Ryu está presente:
  `ls src/device/service/drivers/ryu/` (RyuApiClient.py, RyuDriver.py) y anotarlo con fecha.

## 3. App de referencia (plan v1)

Aprovisionar un **servicio L2 vía la API de TFS** (su REST de context, RB-06 §TFS). No se fuerzan
escenarios reactivos: TFS solo mide E0, E1, E3 (servicio), E5, E8 (matriz de aplicabilidad; sin
filas `tfs`+`E2` — el contrato y el arnés lo imponen).

## 4. Integración con la campaña

- La VM corre en el MISMO escritorio anfitrión para usar el mismo reloj: el arnés del host
  captura el canal OpenFlow del backend Ryu de TFS (`tcp port 6653` desde el host).
- `campaign_runner.py --controller tfs --container <pod-ryu-o-proceso>` — X6-TF adapta el
  `container_name` (es MicroK8s: `crictl ps` para el PID del pod del device service) y lo
  documenta en su campaign_log.
- Las mediciones de la VM NO compiten con las del host: se agendan en ventanas separadas bajo
  `hw.lease` (la lease es del escritorio completo).

## 5. Criterios de salida
- [ ] MicroK8s v1.29.15 verificado (`microk8s version`)
- [ ] Deploy desde `v8.0.0` con commit anotado
- [ ] Humo: servicio L2 aprovisionado por API y una regla instalada en el switch vía backend Ryu
- [ ] Requisitos confirmados contra la guía vigente (citar URL + fecha)
