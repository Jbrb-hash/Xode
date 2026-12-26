def help():  # Helpmenu tonen.
    print(r"""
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
        filesystem.mkdir pad
        filesystem.makedir pad
        filesystem.folder pad

    Bestanden:
        filesystem.touch pad
        filesystem.create pad

    Schrijven:
        filesystem.write pad inhoud
        filesystem.write_file pad inhoud

    Lezen:
        filesystem.read pad
        filesystem.read_file pad
        filesystem.cat pad

    Bestandslijst:
        filesystem.ls [pad]
        filesystem.list [pad]

    Kopiëren:
        filesystem.copy bron doel
        filesystem.cp bron doel

    Verplaatsen:
        filesystem.move bron doel
        filesystem.mv bron doel
        filesystem.rename bron doel

    Verwijderen:
        filesystem.delete pad
        filesystem.remove pad
        filesystem.rm pad

    Controleren:
        filesystem.exists pad
        filesystem.check pad

================================================
""")