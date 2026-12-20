import { BadRequestException, Injectable } from '@nestjs/common';
import { randomUUID } from 'crypto';
import { isValidFileSignature } from './utils/validation.js';

const MAX_FILE_SIZE = 10 * 1024 * 1024;

const ALLOWED_MIME_TYPES = ['application/pdf', 'image/jpeg', 'image/png'];

@Injectable()
export class DocumentsService {
  create(file: Express.Multer.File) {
    if (!file) {
      throw new BadRequestException('File is required.');
    }

    if (!ALLOWED_MIME_TYPES.includes(file.mimetype)) {
      throw new BadRequestException(
        'Only PDF, JPEG, and PNG files are allowed.',
      );
    }

    if (!isValidFileSignature(file)) {
      throw new BadRequestException(
        'File content does not match the declared file type.',
      );
    }

    if (file.size > MAX_FILE_SIZE) {
      throw new BadRequestException('File size must not exceed 10 MB.');
    }

    return {
      documentId: randomUUID(),
      originalFilename: file.originalname,
      mimetype: file.mimetype,
      sizeBytes: file.size,
      status: 'RECEIVED',
    };
  }
}
