import { Test, TestingModule } from '@nestjs/testing';
import { DocumentsService } from './documents.service.js';
import { BadRequestException } from '@nestjs/common';

describe('DocumentsService', () => {
  let service: DocumentsService;

  beforeEach(async () => {
    const module: TestingModule = await Test.createTestingModule({
      providers: [DocumentsService],
    }).compile();

    service = module.get<DocumentsService>(DocumentsService);
  });

  const createFile = (
    mimetype: string,
    buffer: Buffer,
    originalname = 'test-file',
  ): Express.Multer.File =>
    ({
      originalname,
      mimetype,
      buffer,
      size: buffer.length,
    }) as Express.Multer.File;

  it('should be defined', () => {
    expect(service).toBeDefined();
  });
  it('should accept a valid PDF file', () => {
    const file = createFile(
      'application/pdf',
      Buffer.from('%PDF-1.7 test content'),
      'invoice.pdf',
    );

    const result = service.create(file);
    expect(result).toMatchObject({
      originalFilename: 'invoice.pdf',
      mimetype: 'application/pdf',
      status: 'RECEIVED',
    });
  });

  it('should accept a valid JPEG file', () => {
    const file = createFile(
      'image/jpeg',
      Buffer.from([0xff, 0xd8, 0xff, 0xe0, 0x00, 0x10, 0x00, 0x00]),
      'invoice.jpg',
    );
    expect(service.create(file).status).toBe('RECEIVED');
  });
  it('should accept a valid PNG file', () => {
    const file = createFile(
      'image/png',
      Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]),
      'invoice.png',
    );
    expect(service.create(file).status).toBe('RECEIVED');
  });
  it('should teject a PDF with an invalid signature', () => {
    const file = createFile(
      'application/pdf',
      Buffer.from('This is not a PDF'),
    );
    expect(() => service.create(file)).toThrow(BadRequestException);
  });
  it('should reject a JPEG with an invalid signature', () => {
    const file = createFile('image/jpeg', Buffer.from('This is not a JPEG'));
    expect(() => service.create(file)).toThrow(BadRequestException);
  });
  it('should reject a PNG with an invalid signature', () => {
    const file = createFile('image/png', Buffer.from('This is not a PNG'));
    expect(() => service.create(file)).toThrow(BadRequestException);
  });
});
