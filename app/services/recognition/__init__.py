"""One adapter per language."""
from .asl import ASLAdapter
from .international_sign import ISAdapter
from .ssl import SSLAdapter

ADAPTERS = {a.code: a for a in (SSLAdapter(), ASLAdapter(), ISAdapter())}
