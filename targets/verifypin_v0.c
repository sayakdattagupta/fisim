#include <stdint.h>
#include <stddef.h>

int tryc=3;
uint8_t cpin[4] = {0xDE, 0xAD, 0xBE, 0xEF};
uint8_t upin[4];
int auth=0;

int cBytes(const void *arr1, const void *arr2, size_t size) {
    const unsigned char *p1 = (const unsigned char *)arr1;
    const unsigned char *p2 = (const unsigned char *)arr2;

    for (size_t i = 0; i < size; i++) {
        if (p1[i] != p2[i]) {
            return 0;
        }
    }
    return 1;
}

int verify_pin(void) {
    auth=0;
    if(tryc<=0)
        return 0;
    if(cBytes(&cpin,&upin,4)==1)
    {
        auth=1;
        tryc=3;
        return 1;
    }
    else
    {
        auth=0;
        tryc-=1;
        return 0;
    }
}
