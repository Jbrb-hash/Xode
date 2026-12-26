def help():  # Helpmenu tonen.
    print(  # Helptekst tonen.
        r"""
==================== Help ====================
                    beta

Algemene syntax:
    library.command argument[waarde]

Algemene commando's:
    help                         Toon dit helpmenu
    exit                         Sluit de terminal
    import script[pad]           Importeer een script

Filesystem-commando's:

    Mappen:
        filesystem.mkdir pad[pad]
        filesystem.makedir pad[pad]
        filesystem.folder pad[pad]

    Bestanden:
        filesystem.touch pad[pad]
        filesystem.create pad[pad]

    Schrijven:
        filesystem.write pad[pad] inhoud[waarde]
        filesystem.write_file pad[pad] inhoud[waarde]

    Lezen:
        filesystem.read pad[pad]
        filesystem.read_file pad[pad]
        filesystem.cat pad[pad]

    Bestandslijst:
        filesystem.ls pad[pad]
        filesystem.list pad[pad]

    Kopiëren:
        filesystem.copy bron[pad] doel[pad]
        filesystem.cp bron[pad] doel[pad]

    Verplaatsen:
        filesystem.move bron[pad] doel[pad]
        filesystem.mv bron[pad] doel[pad]
        filesystem.rename bron[pad] doel[pad]

    Verwijderen:
        filesystem.delete pad[pad]
        filesystem.remove pad[pad]
        filesystem.rm pad[pad]

    Controleren:
        filesystem.exists pad[pad]
        filesystem.check pad[pad]

================================================
"""  # Helptekst afsluiten.
    )  # Helptekst afdrukken.