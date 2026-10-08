# P-M06-002 — Implementació MDR executable

08/10/2026 · versió 0.2.0 · prototip no aprovat.

Es concreta P-M06-001 amb una entrada M05 incorporada que es recalcula i es contrasta amb l’empremta esperada. La unitat ha de coincidir exactament; no s’accepten conclusions de qualificació introduïdes a mà.

La matriu de cribratge completa era obligatòria com a declaració revisada per regla/subregla; aquesta part queda substituïda per [P-M06-003](P-M06-003-cribratge-derivat.md). El motor conserva les files però les deriva dels fets revisats i de l’abast de software, amb origen explícit. Les excepcions es poden registrar i es deriven a revisió experta. La relació de control també es contrasta amb M05. Si una via sense finalitat pròpia presenta funcions mèdiques pròpies positives, es demana revisió de qualificació.

Els impactes només són necessaris si hi ha decisions diagnòstiques/terapèutiques; el perill immediat només si hi ha monitoratge. Una subcondició verificada positiva amb premissa negativa és contradictòria. No es dedueix absència a partir d’un camp buit.

La Regla 22 queda en revisió experta en aquesta versió: la candidata III correspon al sistema, i no s’atribueix automàticament a un mòdul de software sense delimitar-lo. El sistema tancat amb unitat desconeguda també requereix revisió. Les combinacions amb finalitat pròpia i control continuen en revisió.

La sortida conserva el resultat M05, candidates, cribratge, traça, fets consultats, evidències, mancances, empremtes i classe prèvia. Les classes candidates no són una classe final mentre hi hagi pendents o contradiccions. Els identificadors, metadades i documents aportats no estan autenticats.

El lock M06 fixa el contracte, les taules MDR, les fonts MDR i l’antecedent M05. Els payloads IVDR antics són incompatibles i es rebutgen; no s’ignoren ni es converteixen a MDR. Les polítiques i el contracte defineixen els límits operatius, sense atribuir-los rang normatiu.
