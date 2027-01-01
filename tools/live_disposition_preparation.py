"""Keep the historical command contract without a live preparation path."""
from bootstrap_resolution import REF,TAG,BOOTSTRAP,LIVE_URL,require,hexid

def atomic_command(child,tag):
    require(hexid(child,40) and hexid(tag,40),"invalid exact identities")
    return ["git","-c","protocol.allow=never","-c","protocol.https.allow=always",
            "push","--atomic","--force-with-lease="+REF+":"+BOOTSTRAP,
            "--force-with-lease="+TAG+":",LIVE_URL,child+":"+REF,tag+":"+TAG]

def execute(*args,**kwargs):
    raise ValueError("Live disposition not authorized or installed")

def main():
    raise ValueError("Live disposition preparation retired")

if __name__ == "__main__":
    main()
