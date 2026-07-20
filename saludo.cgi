#!/usr/bin/env bash
# /usr/lib/cgi-bin/rpc/saludo.cgi
# Procedimiento remoto demostrativo (RPC vía CGI)
set -euo pipefail

#--- 1) Lectura de parámetros (marshalling inverso) ---
nombre=""
case "${REQUEST_METHOD:-GET}" in
    GET)
        nombre=$(echo "${QUERY_STRING:-}" | sed -n 's/.*nombre=\([^&]*\).*/\1/p')
        ;;
    POST)
        # Usamos read con timeout para evitar que head bloquee el daemon en Fedora
        if [ "${CONTENT_LENGTH:-0}" -gt 0 ]; then
            read -n "${CONTENT_LENGTH}" -t 2 body || true
            nombre=$(echo "${body:-}" | sed -n 's/.*nombre=\([^&]*\).*/\1/p')
        fi
        ;;
    *)
        printf 'Status: 405 Method Not Allowed\r\n'
        printf 'Content-Type: text/plain; charset=UTF-8\r\n\r\n'
        echo "Método no soportado: $REQUEST_METHOD"
        exit 0
        ;;
esac

# Decodificar URL (manera simple)
nombre=$(printf '%b' "${nombre//%/\\x}")
[ -z "$nombre" ] && nombre="alumna (o) de ESIME"

#--- 2) Selección de representación según el cliente ---
if [[ "${HTTP_ACCEPT:-}" == *json* ]]; then
    printf 'Content-Type: application/json; charset=UTF-8\r\n\r\n'
    printf '{"servicio":"saludo", "resultado": "Hola, %s", "origen": "%s"}\n' \
    "$nombre" "${REMOTE_ADDR:-?}"
else
    printf 'Content-Type: text/plain; charset=UTF-8\r\n\r\n'
    echo "Hola, $nombre petición desde ${REMOTE_ADDR:-?}"
fi
