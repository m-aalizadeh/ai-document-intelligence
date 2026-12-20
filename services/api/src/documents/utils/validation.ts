export function isValidFileSignature(file: Express.Multer.File): boolean {
  const buffer = file.buffer;

  if (!buffer || buffer.length < 8) {
    return false;
  }

  switch (file.mimetype) {
    case 'application/pdf':
      return buffer.subarray(0, 5).toString() === '%PDF-';
    case 'image/jpeg':
      return buffer[0] === 0xff && buffer[1] === 0xd8 && buffer[2] === 0xff;
    case 'image/png':
      return buffer
        .subarray(0, 8)
        .equals(Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]));
    default:
      return false;
  }
}
