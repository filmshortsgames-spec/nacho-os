# Compila los módulos de Kbuild para un kernel. Lo usa DKMS:
#   make KVER=<versión> KSRC=/lib/modules/<versión>/build
KVER ?= $(if $(KERNELRELEASE),$(KERNELRELEASE),$(shell uname -r))
KSRC ?= /lib/modules/$(KVER)/build
# Kernels compilados con Clang (como XanMod) necesitan LLVM=1
LLVM_FLAG := $(if $(shell grep -s '^CONFIG_CC_IS_CLANG=y' $(KSRC)/.config),LLVM=1)

all:
	$(MAKE) -C $(KSRC) M=$(CURDIR) $(LLVM_FLAG) modules

clean:
	$(MAKE) -C $(KSRC) M=$(CURDIR) $(LLVM_FLAG) clean

.PHONY: all clean
