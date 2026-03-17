import { ComponentFixture, TestBed } from '@angular/core/testing';

import { AqiLanding } from './aqi-landing';

describe('AqiLanding', () => {
  let component: AqiLanding;
  let fixture: ComponentFixture<AqiLanding>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      declarations: [AqiLanding]
    })
    .compileComponents();

    fixture = TestBed.createComponent(AqiLanding);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
