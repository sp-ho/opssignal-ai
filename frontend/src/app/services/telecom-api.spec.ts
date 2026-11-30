import { TestBed } from '@angular/core/testing';
import { TelecomApi } from './telecom-api';

describe('TelecomApi', () => {
  let service: TelecomApi;

  beforeEach(() => {
    TestBed.configureTestingModule({});
    service = TestBed.inject(TelecomApi);
  });

  it('should be created', () => {
    expect(service).toBeTruthy();
  });
});
