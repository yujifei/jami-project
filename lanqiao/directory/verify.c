// SPDX-License-Identifier: GPL-3.0-or-later
// Use the same GnuTLS key identifier and signature verification API as OpenDHT.
#include <gnutls/abstract.h>
#include <gnutls/gnutls.h>
#include <string.h>

int verify_mapping(const unsigned char *pem, unsigned pem_size,
                   const unsigned char *signature, unsigned signature_size,
                   const char *name, const unsigned char *expected_id)
{
    gnutls_pubkey_t pk;
    if (gnutls_pubkey_init(&pk) < 0)
        return 0;
    int ok = 0;
    unsigned char id[20];
    size_t n = sizeof(id);
    gnutls_datum_t key = {(unsigned char *)pem, pem_size};
    gnutls_datum_t sig = {(unsigned char *)signature, signature_size};
    gnutls_datum_t data = {(unsigned char *)name, (unsigned)strlen(name)};
    if (gnutls_pubkey_import(pk, &key, GNUTLS_X509_FMT_PEM) < 0
        || gnutls_pubkey_get_key_id(pk, 0, id, &n) < 0 || n != sizeof(id)
        || memcmp(id, expected_id, n) != 0)
        goto done;
    unsigned bits = 0;
    int pk_algo = gnutls_pubkey_get_pk_algorithm(pk, &bits);
    if (!((pk_algo == GNUTLS_PK_RSA && bits >= 2048 && bits <= 8192)
          || (pk_algo == GNUTLS_PK_ECDSA && bits >= 256)))
        goto done;
    gnutls_sign_algorithm_t algo = gnutls_pk_to_sign(pk_algo, GNUTLS_DIG_SHA512);
    ok = algo != GNUTLS_SIGN_UNKNOWN
         && gnutls_pubkey_verify_data2(pk, algo, 0, &data, &sig) >= 0;
done:
    gnutls_pubkey_deinit(pk);
    return ok;
}
