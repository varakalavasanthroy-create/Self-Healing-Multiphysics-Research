function digest = fnv1aHash(payload)
%FNV1AHASH 32-bit FNV-1a digest of a numeric vector, as an 8-character hex string.
%   DIGEST = FNV1AHASH(PAYLOAD) hashes the raw IEEE-754 bytes of PAYLOAD, so
%   two configurations produce the same identifier if and only if every
%   parameter is bit-identical. Used to stamp results with the configuration
%   that produced them.
    arguments
        payload (1,:) double
    end
    bytes = typecast(payload, "uint8");
    hash = uint32(2166136261);
    prime = uint32(16777619);
    for i = 1:numel(bytes)
        hash = bitxor(hash, uint32(bytes(i)));
        hash = uint32(mod(double(hash)*double(prime), 4294967296));
    end
    digest = string(dec2hex(hash, 8));
end
