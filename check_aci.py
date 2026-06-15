from ezdxf.colors import aci2rgb
for a in [7, 11, 30, 31, 41, 51, 61, 131, 211, 213, 252, 254]:
    try:
        rgb = aci2rgb(a)
        print(f'ACI {a:3d} -> RGB({rgb.r},{rgb.g},{rgb.b})')
    except Exception as e:
        print(f'ACI {a:3d} -> LOI: {e}')