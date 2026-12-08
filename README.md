# Truco-ACK — Contador de Tento de Truco Offline para Galaxy Watch (Tizen 5.5)

Placar de truco circular **360×360 AMOLED** que roda **100% offline direto da memória interna do Samsung Galaxy Watch** (sem PC, sem Wi-Fi e sem certificado Samsung).

## Recursos

- **100% offline**: instalado na pasta local do Samsung Internet (`file:///...`), funciona em qualquer churrasco, bar ou mesa sem precisar de computador nem internet.
- **Placar gigante `♥ NÓS` × `♠ ELES`** com toque direto para somar e botão `−1` discreto abaixo de cada pontuação.
- **Botão `TRUCO` progressivo**: sobe `TRUCO (+3)` → `SEIS! (+6)` → `NOVE! (+9)` → `DOZE! (+12)` com anel luminoso na borda redonda e vibração progressiva no pulso (segurar volta para `+1`).
- **Mão de 11 e Mão de Ferro (`11 × 11`)**: destaque automático no topo e na borda.
- **Placar de Quedas** no topo (`0 × 0 •••`) + tela comemorativa de vitória aos 12 pontos.
- **Menu rápido** (toque no placar do topo): **Desfazer (`↩`)**, alternar **Paulista (`1·3·6·9·12`) / Mineiro (`2·4·8·10·12`)**, **Zerar 0×0** e **Zerar Tudo**.
- **Auto-save (`localStorage`)**: mantém o placar e as quedas salvos mesmo se a tela apagar ou fechar.

## Como instalar no relógio

1. Conecte o relógio e o computador no mesmo Wi-Fi (com Depuração ativa no relógio).
2. Execute o instalador (localiza o relógio automaticamente pelo `WATCH_MAC` do `.env`):
   - **Windows**: duplo clique em `instalar_truco.bat`
   - **macOS / Linux**: `chmod +x instalar_truco.sh && ./instalar_truco.sh`
3. Assim que o placar abrir no relógio, toque nos **`⋮`** na borda direita do Samsung Internet → **Adicionar aos Favoritos**.

Depois disso, pode desligar o Wi-Fi e o PC — o marcador abre direto dos Favoritos do relógio em qualquer lugar!
