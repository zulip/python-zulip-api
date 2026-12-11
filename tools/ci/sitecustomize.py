# The "Zulip server CI" workflow puts this directory on PYTHONPATH when it
# runs the server's tools/test-api. Python imports a module with this name
# whenever it starts, so this applies to every Python process that test-api
# starts, including the development server:
# https://docs.python.org/3/library/site.html#module-sitecustomize
#
# Python 3.14 changed the default multiprocessing start method on Linux from
# fork to forkserver. The server's realm export, which test-api runs, fails
# with forkserver, as its worker processes start without Django set up. The
# server's tools/test-backend also switches back to fork:
# https://github.com/zulip/zulip/commit/ce2c9c2dc4
#
# Remove this file once the server versions we test on Python 3.14 and newer
# include https://github.com/zulip/zulip/pull/39726, which sets up Django in
# those worker processes.
import multiprocessing

multiprocessing.set_start_method("fork")
