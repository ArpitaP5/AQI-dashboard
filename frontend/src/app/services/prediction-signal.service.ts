import { Injectable } from '@angular/core';
import { BehaviorSubject, Observable } from 'rxjs';

@Injectable({ providedIn: 'root' })
export class PredictionSignalService {
  private predictionSubject = new BehaviorSubject<any>(null);

  

  setPrediction(result: any) {
    this.predictionSubject.next(result);
  }

  getPrediction(): Observable<any> {
    return this.predictionSubject.asObservable();
  }
}
