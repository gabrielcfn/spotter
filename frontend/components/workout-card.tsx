import type { Workout } from "../lib/demo";

export function WorkoutCard({ workout }: { workout: Workout }) {
  return (
    <article className="workout-card" aria-label={`Treino ${workout.name}: ${workout.focus}`}>
      <div className="workout-heading">
        <span className="workout-letter" aria-hidden="true">{workout.name}</span>
        <div>
          <h4>Treino {workout.name}</h4>
          <p>{workout.focus}</p>
        </div>
      </div>
      <p className="exercise-count">{workout.exercises.length} exercícios · sugestões por série</p>
      <details>
        <summary>Ver exercícios <span aria-hidden="true">+</span></summary>
        <div className="exercise-list">
          {workout.exercises.map((exercise) => (
            <section className="exercise" key={exercise.id}>
              <h5>{exercise.name}</h5>
              <table>
                <caption className="sr-only">Séries de {exercise.name}</caption>
                <thead>
                  <tr><th scope="col">Série</th><th scope="col">Reps</th><th scope="col">Kg</th></tr>
                </thead>
                <tbody>
                  {exercise.sets.map((set) => (
                    <tr key={set.id}>
                      <th scope="row">{set.position + 1}</th>
                      <td>{set.reps}</td>
                      <td>{set.weightKg}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </section>
          ))}
        </div>
      </details>
    </article>
  );
}
