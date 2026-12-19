# Guia Operacional e Runbook de Incidentes

## 1. Classificação de Severidade (SLA)
- **SEV-1 (Crítico):** indisponibilidade total de serviço principal ou impacto generalizado em clientes. Resposta inicial em até **15 minutos**.
- **SEV-2 (Alto):** degradação severa de funcionalidade importante com contorno parcial. Resposta inicial em até **1 hora**.
- **SEV-3 (Médio/Baixo):** falhas pontuais, bugs visuais ou dúvidas operacionais sem parada crítica. Resposta inicial em até **4 horas úteis**.

## 2. Passo a Passo em Caso de Incidente (SEV-1 / SEV-2)
1. **Identificar e registrar:** abrir o registro do incidente informando horário de início, serviço afetado e impacto observado.
2. **Designar responsável:** definir o *Incident Commander* (quem coordena) e o *Comms Lead* (quem atualiza stakeholders).
3. **Mitigar primeiro:** priorizar restaurar o serviço (rollback, reinício controlado ou contingência) antes de iniciar investigações longas.
4. **Comunicar:** enviar atualizações a cada 30 minutos em incidentes SEV-1 até a estabilização.
5. **Pós-mortem:** após a resolução, registrar a causa raiz e as ações preventivas em até **3 dias úteis**, sem foco em culpa individual.