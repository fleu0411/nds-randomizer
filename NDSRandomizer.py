import sys
if __name__ == '__main__':
    import os
    args = sys.argv[1:]
    if len(args) == 1 and not args[0].startswith('-') and os.path.isfile(args[0]):
        from ndsrand.gui import main; main(args[0])       # ROM dropped onto the exe
    elif args:
        from ndsrand.cli import main; sys.exit(main())
    else:
        from ndsrand.gui import main; main()
