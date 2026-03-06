voglio definire un nuovo mcp chiamato secondbrain usando mcp toolbox.
L'estensione definisce all'interno di una cartella dbs vari database sqLite.

Obiettivo dell'mcp èì quello di organizzare e archiviare dati come Obsidian ma per una AI come gemini cli.
Ogni database rappresenta un'area di interessa mentre le tabelle rappresentano i concetti chiave con le loro caratteristiche definite dagli attributi

Al momento vengono definiti i seguenti tools
SecondBrain
- db
	rename
	create
	delete
	refresh
	update in caso di aggiornamenti sqlite
	show per mostrare la tabella in console
- /scan prompt ricerca tra i db le tabelle migliori da usare per definire un contesto 
- /ask per chiedere ai database
-	/ask dbs.tables indico le tabelle coinvolte



