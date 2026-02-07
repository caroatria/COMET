import matplotlib.pyplot as plt
import seaborn as sns

def plot_side_by_side_boxplots(
    df,
    x = "full_name",
    title = "Performance across MD datasets",
    outfile = None,
    runtime_col="runtime",
    q_col="Q",
    figsize=(18, 6),
    palette="Set2"
):
    """
    Plot side-by-side boxplots for runtime and Q.

    Parameters
    ----------
    df : pandas.DataFrame
        Input dataframe
    x : str
        Column name for x-axis (e.g. algorithm name)
    title : str
        Overall figure title
    outfile : str
        Path to save the figure
    runtime_col : str, optional
        Column name for runtime values
    q_col : str, optional
        Column name for Q values
    figsize : tuple, optional
        Figure size
    palette : str, optional
        Seaborn color palette
    """

    fig, axes = plt.subplots(1, 2, figsize=figsize, sharex=True)

    # ---- Left: Runtime ----
    sns.boxplot(
        data=df,
        x=x,
        y=runtime_col,
        palette=palette,
        ax=axes[0]
    )
    axes[0].set_ylabel("Runtime")
    axes[0].set_xlabel("Algorithm")
    axes[0].set_title("Runtime")
    axes[0].grid(axis="y")

    # ---- Right: Q ----
    sns.boxplot(
        data=df,
        x=x,
        y=q_col,
        palette=palette,
        ax=axes[1]
    )
    axes[1].set_ylabel("Q")
    axes[1].set_xlabel("Algorithm")
    axes[1].set_title("Q")
    axes[1].grid(axis="y")

    # Ticks and label rotation
    for ax in axes:
        ax.tick_params(axis="x", labelsize=10)
        ax.tick_params(axis="y", labelsize=10)
        ax.set_xticklabels(ax.get_xticklabels(), rotation=45, ha="right")

    # Overall title
    fig.suptitle(title, fontsize=14)

    plt.tight_layout(rect=[0, 0, 1, 0.95])
    
    if outfile:
        plt.savefig(outfile, dpi=300)
    plt.show()


import matplotlib.pyplot as plt
import seaborn as sns

def plot_side_by_side_boxplots(
    df,
    x="full_name",
    title="Performance across MD datasets",
    outfile=None,
    runtime_col="runtime",
    q_col="Q",
    figsize=(18, 6),
    palette="Set2",
    label_fontsize=16,
    tick_fontsize=14,
    subplot_title_fontsize=16,
    suptitle_fontsize=18
):
    """
    Plot side-by-side boxplots for runtime and Q.

    Parameters
    ----------
    df : pandas.DataFrame
        Input dataframe
    x : str
        Column name for x-axis (e.g. algorithm name)
    title : str
        Overall figure title
    outfile : str or None
        Path to save the figure
    runtime_col : str, optional
        Column name for runtime values
    q_col : str, optional
        Column name for Q values
    figsize : tuple, optional
        Figure size
    palette : str, optional
        Seaborn color palette
    label_fontsize : int, optional
        Font size for axis labels
    tick_fontsize : int, optional
        Font size for tick labels
    subplot_title_fontsize : int, optional
        Font size for subplot titles
    suptitle_fontsize : int, optional
        Font size for overall title
    """

    fig, axes = plt.subplots(1, 2, figsize=figsize, sharex=True)

    # ---- Left: Runtime ----
    sns.boxplot(
        data=df,
        x=x,
        y=runtime_col,
        palette=palette,
        ax=axes[0]
    )
    axes[0].set_ylabel("Runtime", fontsize=label_fontsize)
    axes[0].set_xlabel("Algorithm", fontsize=label_fontsize)
    axes[0].set_title("Runtime", fontsize=subplot_title_fontsize)
    axes[0].grid(axis="y")

    # ---- Right: Q ----
    sns.boxplot(
        data=df,
        x=x,
        y=q_col,
        palette=palette,
        ax=axes[1]
    )
    axes[1].set_ylabel("Q", fontsize=label_fontsize)
    axes[1].set_xlabel("Algorithm", fontsize=label_fontsize)
    axes[1].set_title("Q", fontsize=subplot_title_fontsize)
    axes[1].grid(axis="y")

    # Ticks and label rotation
    for ax in axes:
        ax.tick_params(axis="x", labelsize=tick_fontsize)
        ax.tick_params(axis="y", labelsize=tick_fontsize)
        ax.set_xticklabels(ax.get_xticklabels(), rotation=45, ha="right")

    # Overall title
    fig.suptitle(title, fontsize=suptitle_fontsize)

    plt.tight_layout(rect=[0, 0, 1, 0.95])

    if outfile:
        plt.savefig(outfile, dpi=300)
    plt.show()
    
    
    
def plot_side_by_side_boxplots(
    df,
    x="full_name",
    title="Performance across MD datasets",
    outfile=None,
    runtime_col="runtime",
    q_col="Q",
    figsize=(18, 6),
    palette="Set2",
    label_fontsize=20,
    tick_fontsize=18,
    subplot_title_fontsize=18,
    suptitle_fontsize=20,
    separate_plots=True,
):
    """
    Plot boxplots for runtime and Q, either side-by-side or as separate figures.
    """

    def _format_ax(ax, ylabel, plot_title):
        ax.set_ylabel(ylabel, fontsize=label_fontsize)
        #ax.set_xlabel("Algorithm", fontsize=label_fontsize)
        #ax.set_title(plot_title, fontsize=subplot_title_fontsize)
        ax.grid(axis="y")
        ax.tick_params(axis="x", labelsize=tick_fontsize)
        ax.tick_params(axis="y", labelsize=tick_fontsize)
        ax.set_xticklabels(ax.get_xticklabels(), rotation=45, ha="right")

    # ==========================
    # Separate figures
    # ==========================
    if separate_plots:
        # ---- Runtime ----
        fig, ax = plt.subplots(figsize=figsize)
        sns.boxplot(data=df, x=x, y=runtime_col, palette=palette, ax=ax)
        _format_ax(ax, "Runtime", "Runtime")
        fig.suptitle(title, fontsize=suptitle_fontsize)
        plt.tight_layout(rect=[0, 0, 1, 0.95])

        if outfile:
            plt.savefig(f"{outfile}_runtime.png", dpi=300)
        plt.show()

        # ---- Q ----
        fig, ax = plt.subplots(figsize=figsize)
        sns.boxplot(data=df, x=x, y=q_col, palette=palette, ax=ax)
        _format_ax(ax, "Q", "Q")
        fig.suptitle(title, fontsize=suptitle_fontsize)
        plt.tight_layout(rect=[0, 0, 1, 0.95])

        if outfile:
            plt.savefig(f"{outfile}_Q.png", dpi=300)
        plt.show()

        return

    # ==========================
    # Side-by-side subplots
    # ==========================
    fig, axes = plt.subplots(1, 2, figsize=figsize, sharex=True)

    sns.boxplot(data=df, x=x, y=runtime_col, palette=palette, ax=axes[0])
    _format_ax(axes[0], "Runtime", "Runtime")

    sns.boxplot(data=df, x=x, y=q_col, palette=palette, ax=axes[1])
    _format_ax(axes[1], "Q", "Q")

    fig.suptitle(title, fontsize=suptitle_fontsize)
    plt.tight_layout(rect=[0, 0, 1, 0.95])

    if outfile:
        plt.savefig(outfile, dpi=300)
    plt.show()




def plot_side_by_side_boxplots(
    df,
    x="full_name",
    title="Performance across MD datasets",
    outfile=None,
    runtime_col="runtime",
    q_col="Q",
    figsize=(18, 6),
    palette="Set2",
    label_fontsize=16,
    tick_fontsize=14,
    subplot_title_fontsize=16,
    suptitle_fontsize=18,
    separate_plots=False,
    box_colors=None,   # dict mapping category -> color
    order=None         # list specifying x-axis order
):
    """
    Plot boxplots for runtime and Q, either side-by-side or as separate figures,
    with custom colors and ordering.
    """

    def _format_ax(ax, ylabel, plot_title):
        ax.set_ylabel(ylabel, fontsize=label_fontsize)
        #ax.set_xlabel("Algorithm", fontsize=label_fontsize)
        #ax.set_title(plot_title, fontsize=subplot_title_fontsize)
        ax.grid(axis="y")
        ax.tick_params(axis="x", labelsize=tick_fontsize)
        ax.tick_params(axis="y", labelsize=tick_fontsize)
        ax.set_xticklabels(ax.get_xticklabels(), rotation=45, ha="right")

    # ------------------------
    # Separate plots
    # ------------------------
    if separate_plots:
        for col, name in zip([runtime_col, q_col], ["Runtime", "Q"]):
            fig, ax = plt.subplots(figsize=figsize)
            sns.boxplot(
                data=df,
                x=x,
                y=col,
                palette=box_colors if box_colors else palette,
                order=order,
                ax=ax
            )
            _format_ax(ax, name, name)
            fig.suptitle(title, fontsize=suptitle_fontsize)
            plt.tight_layout(rect=[0, 0, 1, 0.95])
            if outfile:
                plt.savefig(f"{outfile}_{name}.png", dpi=300)
            plt.show()
        return

    # ------------------------
    # Side-by-side subplots
    # ------------------------
    fig, axes = plt.subplots(1, 2, figsize=figsize, sharex=True)
    for ax, col, name in zip(axes, [runtime_col, q_col], ["Runtime", "Q"]):
        sns.boxplot(
            data=df,
            x=x,
            y=col,
            palette=box_colors if box_colors else palette,
            order=order,
            ax=ax
        )
        _format_ax(ax, name, name)

    fig.suptitle(title, fontsize=suptitle_fontsize)
    plt.tight_layout(rect=[0, 0, 1, 0.95])
    if outfile:
        plt.savefig(outfile, dpi=300)
    plt.show()



def plot_side_by_side_boxplots(
    df,
    x="full_name",
    title="Performance across MD datasets",
    outfile=None,
    runtime_col="runtime",
    q_col="Q",
    figsize=(18, 6),
    palette="Set2",
    label_fontsize=16,
    tick_fontsize=14,
    subplot_title_fontsize=16,
    suptitle_fontsize=18,
    separate_plots=False,
    box_colors=None,   # dict mapping category -> color
    order=None         # list specifying x-axis order
):
    """
    Plot boxplots for runtime and Q, either side-by-side or as separate figures,
    with custom colors and ordering.
    """

    def _format_ax(ax, ylabel, plot_title):
        ax.set_ylabel(ylabel, fontsize=label_fontsize)
        ax.set_xlabel("Algorithm", fontsize=label_fontsize)
        ax.set_title(plot_title, fontsize=subplot_title_fontsize)
        ax.grid(axis="y")
        ax.tick_params(axis="x", labelsize=tick_fontsize)
        ax.tick_params(axis="y", labelsize=tick_fontsize)
        ax.set_xticklabels(ax.get_xticklabels(), rotation=45, ha="right")

    # ------------------------
    # Separate plots
    # ------------------------
    if separate_plots:
        for col, name in zip([runtime_col, q_col], ["Runtime", "Q"]):
            fig, ax = plt.subplots(figsize=figsize)
            sns.boxplot(
                data=df,
                x=x,
                y=col,
                palette=box_colors if box_colors else palette,
                order=order,
                ax=ax
            )
            _format_ax(ax, name, name)
            fig.suptitle(title, fontsize=suptitle_fontsize)
            plt.tight_layout(rect=[0, 0, 1, 0.95])
            if outfile:
                plt.savefig(f"{outfile}_{name}.png", dpi=300)
            plt.show()
        return

    # ------------------------
    # Side-by-side subplots
    # ------------------------
    fig, axes = plt.subplots(1, 2, figsize=figsize, sharex=True)
    for ax, col, name in zip(axes, [runtime_col, q_col], ["Runtime", "Q"]):
        sns.boxplot(
            data=df,
            x=x,
            y=col,
            palette=box_colors if box_colors else palette,
            order=order,
            ax=ax
        )
        _format_ax(ax, name, name)

    fig.suptitle(title, fontsize=suptitle_fontsize)
    plt.tight_layout(rect=[0, 0, 1, 0.95])
    if outfile:
        plt.savefig(outfile, dpi=300)
    plt.show()
